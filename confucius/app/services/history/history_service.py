import json
import os
from datetime import datetime
from typing import List, Dict, Optional
import uuid

class HistoryService:
    """Manages conversation history with persistent storage."""

    def __init__(self, data_dir: str = "/data/conversations"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)

    def create_session(self) -> str:
        """Create new conversation session."""
        session_id = str(uuid.uuid4())
        session_data = {
            "session_id": session_id,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "messages": []
        }
        self._save_session(session_id, session_data)
        return session_id

    def add_message(self, session_id: str, role: str, content: str,
                   action: Dict = None):
        """Add message to session history."""
        session = self.get_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")

        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat()
        }
        if action:
            message["action"] = action

        session["messages"].append(message)
        session["updated_at"] = datetime.utcnow().isoformat()
        self._save_session(session_id, session)

    def get_session(self, session_id: str) -> Optional[Dict]:
        """Load session from file."""
        filepath = self._get_filepath(session_id)
        if not os.path.exists(filepath):
            return None

        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading session {session_id}: {e}")
            return None

    def get_messages(self, session_id: str, limit: int = None) -> List[Dict]:
        """Get messages in OpenAI format."""
        session = self.get_session(session_id)
        if not session:
            return []

        messages = [{"role": m["role"], "content": m["content"]}
                   for m in session["messages"]]

        if limit:
            messages = messages[-limit:]

        return messages

    def list_sessions(self) -> List[Dict]:
        """List all sessions with metadata, sorted by most recent first."""
        try:
            files = os.listdir(self.data_dir)
            sessions = []

            for f in files:
                if f.endswith('.json'):
                    session_id = f.replace('.json', '')
                    session = self.get_session(session_id)
                    if session:
                        sessions.append({
                            "session_id": session_id,
                            "title": session.get("title"),
                            "created_at": session.get("created_at"),
                            "updated_at": session.get("updated_at"),
                            "message_count": len(session.get("messages", []))
                        })

            # Sort by updated_at, most recent first
            sessions.sort(key=lambda x: x.get("updated_at", ""), reverse=True)
            return sessions
        except Exception as e:
            print(f"Error listing sessions: {e}")
            return []

    def rename_session(self, session_id: str, title: str):
        """Set a display title on a session."""
        session = self.get_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        session["title"] = title
        session["updated_at"] = datetime.utcnow().isoformat()
        self._save_session(session_id, session)

    def delete_session(self, session_id: str):
        """Delete session file."""
        filepath = self._get_filepath(session_id)
        if os.path.exists(filepath):
            os.remove(filepath)

    def _get_filepath(self, session_id: str) -> str:
        """Get filepath for session."""
        return os.path.join(self.data_dir, f"{session_id}.json")

    def _save_session(self, session_id: str, session_data: Dict):
        """Save session to file."""
        filepath = self._get_filepath(session_id)
        with open(filepath, 'w') as f:
            json.dump(session_data, f, indent=2)
