"""Job manager for background command execution."""
import uuid
import time
import logging
from collections import deque
from gevent.event import AsyncResult

logger = logging.getLogger(__name__)

class JobManager:
    """Manages background jobs and their events for polling."""

    def __init__(self):
        self._jobs = {}
        self._pending_approvals = {}  # approval_id -> AsyncResult
        # Keep jobs for 1 hour
        self._retention_period = 3600

    def create_job(self, session_id: str) -> str:
        """Create a new job and return its ID."""
        job_id = str(uuid.uuid4())
        self._jobs[job_id] = {
            "id": job_id,
            "session_id": session_id,
            "status": "running",
            "events": [],
            "created_at": time.time(),
            "updated_at": time.time()
        }
        self._cleanup_old_jobs()
        return job_id

    def add_event(self, job_id: str, event_type: str, event_data: dict):
        """Add an event to a job."""
        if job_id not in self._jobs:
            logger.warning(f"Attempted to add event to non-existent job {job_id}")
            return

        job = self._jobs[job_id]
        event = {
            "type": event_type,
            "timestamp": time.time(),
            **event_data
        }
        job["events"].append(event)
        job["updated_at"] = time.time()
        logger.info(f"Added event {event_type} to job {job_id}")

    def complete_job(self, job_id: str, result: dict = None, error: str = None):
        """Mark a job as completed or failed."""
        if job_id not in self._jobs:
            return

        job = self._jobs[job_id]
        if error:
            job["status"] = "error"
            job["error"] = error
            # Add error event
            self.add_event(job_id, "error", {"error": error})
        else:
            job["status"] = "completed"
            job["result"] = result
            # Add completion event logic if needed, but usually the last event is enough

        job["updated_at"] = time.time()
        logger.info(f"Job {job_id} finished with status: {job['status']}")

    def get_job_update(self, job_id: str, start_index: int = 0) -> dict:
        """Get events starting from index and current status."""
        if job_id not in self._jobs:
            return None

        job = self._jobs[job_id]
        events = job["events"][start_index:]
        
        return {
            "job_id": job_id,
            "status": job["status"],
            "events": events,
            "next_index": start_index + len(events)
        }

    def _cleanup_old_jobs(self):
        """Remove old jobs."""
        now = time.time()
        to_remove = []
        for job_id, job in self._jobs.items():
            if now - job["created_at"] > self._retention_period:
                to_remove.append(job_id)
        
        for job_id in to_remove:
            del self._jobs[job_id]

    def request_approval(self, job_id: str, tool_name: str, arguments: dict) -> bool:
        """
        Request user approval for a tool execution.
        Blocks until approval is received or rejected.
        
        Returns:
            bool: True if approved, False if rejected
        """
        if job_id not in self._jobs:
            logger.error(f"Requesting approval for non-existent job {job_id}")
            return False
            
        approval_id = str(uuid.uuid4())
        result = AsyncResult()
        self._pending_approvals[approval_id] = result
        
        # Emit approval request event
        self.add_event(job_id, "approval_request", {
            "approval_id": approval_id,
            "tool_name": tool_name,
            "arguments": arguments
        })
        
        logger.info(f"Job {job_id} waiting for approval {approval_id} for tool {tool_name}")
        
        try:
            # Wait for approval (timeout after 5 minutes)
            approved = result.get(timeout=300)
            return approved
        except Exception as e:
            logger.error(f"Approval wait failed or timed out: {e}")
            return False
        finally:
            # Cleanup
            if approval_id in self._pending_approvals:
                del self._pending_approvals[approval_id]

    def submit_approval(self, approval_id: str, approved: bool) -> bool:
        """
        Submit a decision for a pending approval.
        
        Returns:
            bool: True if approval was found and processed
        """
        if approval_id not in self._pending_approvals:
            logger.warning(f"Received decision for unknown approval {approval_id}")
            return False
            
        result = self._pending_approvals[approval_id]
        result.set(approved)
        logger.info(f"Approval {approval_id} decision received: {approved}")
        return True

# Singleton instance
_job_manager = JobManager()

def get_job_manager():
    """Get the singleton job manager."""
    return _job_manager
