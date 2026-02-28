"""Command execution routes."""
from flask import Blueprint, jsonify, request
import config
from services.commands.command_service import CommandService
import logging
import traceback
import json

logger = logging.getLogger(__name__)
bp = Blueprint('commands', __name__)

# Initialize command service (will be done once at startup)
_command_service = None

def get_command_service():
    """Get or create command service instance."""
    global _command_service
    if _command_service is None:
        _command_service = CommandService(
            ai_provider=config.get_ai_provider(),
            tool_executor=config.get_tool_executor(),
            history_service=config.get_history_service()
        )
    return _command_service

@bp.route("/api/command", methods=["POST"])
def execute_command():
    """Execute natural language command with tool calling."""
    data = request.json
    prompt = data.get("prompt")
    session_id = data.get("session_id")

    if not prompt:
        return jsonify({"error": "No prompt provided"}), 400

    try:
        command_service = get_command_service()
        result = command_service.execute_command(prompt, session_id)
        return jsonify(result)
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error("=== Request Failed (exception) ===")
        logger.error(f"Exception: {str(e)}")
        logger.error("Traceback:")
        traceback.print_exc()

        # Try to save error to history
        try:
            history_service = config.get_history_service()
            error_msg = f"Error: {str(e)}"
            history_service.add_message(
                session_id,
                "assistant",
                f"Error occurred: {error_msg}",
                action={"error": str(e), "type": type(e).__name__}
            )
        except:
            pass  # Don't fail if we can't save error

        return jsonify({"error": str(e)}), 500


@bp.route("/api/command/async", methods=["POST"])
def execute_command_async():
    """Start async command execution and return job ID."""
    data = request.json
    prompt = data.get("prompt")
    session_id = data.get("session_id")

    if not prompt:
        return jsonify({"error": "No prompt provided"}), 400

    from services.commands.job_manager import get_job_manager
    import gevent

    job_manager = get_job_manager()
    job_id = job_manager.create_job(session_id)

    def worker():
        """Background worker to run the command."""
        try:
            command_service = get_command_service()
            
            # Execute command with callback that updates job manager
            def event_callback(event_type, event_data):
                job_manager.add_event(job_id, event_type, event_data)

            result = command_service.execute_command(
                prompt,
                session_id,
                event_callback=event_callback,
                job_id=job_id
            )
            
            # Send final result
            final_event = {
                'type': 'message',
                'response': result['response'],
                'session_id': result.get('session_id')
            }
            job_manager.add_event(job_id, 'message', final_event)
            job_manager.complete_job(job_id, result=result)
            
        except Exception as e:
            logger.error(f"Async execution error: {e}")
            logger.error("Traceback:")
            traceback.print_exc()
            job_manager.complete_job(job_id, error=str(e))

    # Spawn the worker
    gevent.spawn(worker)
    
    return jsonify({"job_id": job_id, "status": "started"})

@bp.route("/api/command/poll/<job_id>", methods=["GET"])
def poll_command(job_id):
    """Poll for job updates."""
    from services.commands.job_manager import get_job_manager
    job_manager = get_job_manager()
    
    start_index = int(request.args.get('start_index', 0))
    update = job_manager.get_job_update(job_id, start_index)
    
    if not update:
        return jsonify({"error": "Job not found"}), 404
        
    return jsonify(update)


@bp.route("/api/command/approve", methods=["POST"])
def approve_command():
    """Submit approval decision for a tool execution."""
    data = request.json
    approval_id = data.get("approval_id")
    approved = data.get("approved")
    
    if not approval_id or approved is None:
        return jsonify({"error": "Missing approval_id or approved status"}), 400
        
    from services.commands.job_manager import get_job_manager
    job_manager = get_job_manager()
    
    success = job_manager.submit_approval(approval_id, approved)
    
    if not success:
        return jsonify({"error": "Approval request not found or expired"}), 404
        
    return jsonify({"success": True})
