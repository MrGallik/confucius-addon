"""Session management routes."""
from flask import Blueprint, jsonify, request
import config
import logging

logger = logging.getLogger(__name__)
bp = Blueprint('sessions', __name__)

@bp.route("/api/sessions", methods=["POST"])
def create_session():
    """Create a new conversation session."""
    history_service = config.get_history_service()
    try:
        session_id = history_service.create_session()
        logger.info(f"📝 Created new session: {session_id}")
        return jsonify({"session_id": session_id})
    except Exception as e:
        logger.error(f"Failed to create session: {e}")
        return jsonify({"error": str(e)}), 500

@bp.route("/api/sessions/<session_id>", methods=["GET"])
def get_session(session_id):
    """Get conversation history for a session."""
    history_service = config.get_history_service()
    session = history_service.get_session(session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404
    return jsonify(session)

@bp.route("/api/sessions", methods=["GET"])
def list_sessions():
    """List all conversation sessions."""
    history_service = config.get_history_service()
    sessions = history_service.list_sessions()
    return jsonify({"sessions": sessions})

@bp.route("/api/sessions/<session_id>", methods=["PATCH"])
def rename_session(session_id):
    """Rename a conversation session."""
    history_service = config.get_history_service()
    data = request.get_json(silent=True) or {}
    title = data.get("title", "").strip()
    if not title:
        return jsonify({"error": "title is required"}), 400
    try:
        history_service.rename_session(session_id, title)
        logger.info(f"✏️  Renamed session {session_id} to '{title}'")
        return jsonify({"success": True})
    except Exception as e:
        logger.error(f"Failed to rename session {session_id}: {e}")
        return jsonify({"error": str(e)}), 500

@bp.route("/api/sessions/<session_id>", methods=["DELETE"])
def delete_session(session_id):
    """Delete a conversation session."""
    history_service = config.get_history_service()
    try:
        history_service.delete_session(session_id)
        logger.info(f"🗑️  Deleted session: {session_id}")
        return jsonify({"success": True, "message": "Session deleted"})
    except Exception as e:
        logger.error(f"Failed to delete session {session_id}: {e}")
        return jsonify({"error": str(e)}), 500
