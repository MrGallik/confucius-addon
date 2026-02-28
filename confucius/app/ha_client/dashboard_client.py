"""
Home Assistant Lovelace dashboard management via WebSocket API.
"""

import json
from typing import Dict, Optional

from .ws_helper import ws_connect


def _extract_error(result: dict) -> str:
    error_info = result.get("error", {})
    return error_info.get("message", "Unknown error") if isinstance(error_info, dict) else str(error_info)


class DashboardClient:
    """WebSocket client for Lovelace dashboard operations."""

    def __init__(self, base_url: str, token: str):
        self.base_url = base_url
        self.token = token

    def list_dashboards_ws(self) -> Dict:
        """
        List all Lovelace dashboards.

        Returns:
            dict: {"success": True, "dashboards": [...]} or {"success": False, "error": "..."}
        """
        try:
            ws = ws_connect(self.base_url, self.token)
            ws.send(json.dumps({"id": 1, "type": "lovelace/dashboards/list"}))
            result = json.loads(ws.recv())
            ws.close()

            if result.get("success"):
                return {"success": True, "dashboards": result.get("result", [])}
            return {"success": False, "error": _extract_error(result)}

        except Exception as e:
            return {"success": False, "error": f"Failed to list dashboards: {str(e)}"}

    def get_dashboard_config_ws(self, url_path: Optional[str] = None) -> Dict:
        """
        Get Lovelace dashboard configuration.

        Args:
            url_path: Dashboard URL path (None for default dashboard)

        Returns:
            dict: {"success": True, "config": {...}} or {"success": False, "error": "..."}
        """
        try:
            ws = ws_connect(self.base_url, self.token)

            payload = {"id": 1, "type": "lovelace/config"}
            if url_path:
                payload["url_path"] = url_path

            ws.send(json.dumps(payload))
            result = json.loads(ws.recv())
            ws.close()

            if result.get("success"):
                return {"success": True, "config": result.get("result", {})}
            return {"success": False, "error": _extract_error(result)}

        except Exception as e:
            return {"success": False, "error": f"Failed to get dashboard config: {str(e)}"}

    def save_dashboard_config_ws(self, config: Dict, url_path: Optional[str] = None) -> Dict:
        """
        Save Lovelace dashboard configuration.

        Args:
            config: Full dashboard configuration
            url_path: Dashboard URL path (None for default)

        Returns:
            dict: {"success": True} or {"success": False, "error": "..."}
        """
        try:
            ws = ws_connect(self.base_url, self.token)

            payload = {"id": 1, "type": "lovelace/config/save", "config": config}
            if url_path:
                payload["url_path"] = url_path

            ws.send(json.dumps(payload))
            result = json.loads(ws.recv())
            ws.close()

            if result.get("success"):
                return {"success": True}
            return {"success": False, "error": _extract_error(result)}

        except Exception as e:
            return {"success": False, "error": f"Failed to save dashboard config: {str(e)}"}

    def create_dashboard_ws(self, url_path: str, title: str,
                            icon: Optional[str] = None,
                            require_admin: bool = False,
                            show_in_sidebar: bool = True) -> Dict:
        """
        Create a new Lovelace dashboard.

        Args:
            url_path: URL path for the dashboard (must contain hyphen)
            title: Dashboard title shown in sidebar
            icon: Optional MDI icon
            require_admin: Require admin access
            show_in_sidebar: Show in sidebar navigation

        Returns:
            dict: {"success": True, "dashboard": {...}} or {"success": False, "error": "..."}
        """
        try:
            ws = ws_connect(self.base_url, self.token)

            payload = {
                "id": 1,
                "type": "lovelace/dashboards/create",
                "url_path": url_path,
                "title": title,
                "require_admin": require_admin,
                "show_in_sidebar": show_in_sidebar
            }
            if icon:
                payload["icon"] = icon

            ws.send(json.dumps(payload))
            result = json.loads(ws.recv())
            ws.close()

            if result.get("success"):
                return {"success": True, "dashboard": result.get("result", {}), "url_path": url_path}
            return {"success": False, "error": _extract_error(result)}

        except Exception as e:
            return {"success": False, "error": f"Failed to create dashboard: {str(e)}"}

    def update_dashboard_ws(self, dashboard_id: str, **updates) -> Dict:
        """
        Update dashboard metadata.

        Args:
            dashboard_id: Dashboard ID (same as url_path)
            **updates: Fields to update (title, icon, require_admin, show_in_sidebar)

        Returns:
            dict: {"success": True, ...} or {"success": False, "error": "..."}
        """
        try:
            ws = ws_connect(self.base_url, self.token)

            payload = {
                "id": 1,
                "type": "lovelace/dashboards/update",
                "dashboard_id": dashboard_id,
                **updates
            }

            ws.send(json.dumps(payload))
            result = json.loads(ws.recv())
            ws.close()

            if result.get("success"):
                return {"success": True, "dashboard_id": dashboard_id, "result": result.get("result", {})}
            return {"success": False, "error": _extract_error(result)}

        except Exception as e:
            return {"success": False, "error": f"Failed to update dashboard: {str(e)}"}

    def delete_dashboard_ws(self, dashboard_id: str) -> Dict:
        """
        Delete a dashboard.

        Args:
            dashboard_id: Dashboard ID to delete

        Returns:
            dict: {"success": True} or {"success": False, "error": "..."}
        """
        try:
            ws = ws_connect(self.base_url, self.token)

            ws.send(json.dumps({"id": 1, "type": "lovelace/dashboards/delete", "dashboard_id": dashboard_id}))
            result = json.loads(ws.recv())
            ws.close()

            if result.get("success"):
                return {"success": True, "dashboard_id": dashboard_id}
            return {"success": False, "error": _extract_error(result)}

        except Exception as e:
            return {"success": False, "error": f"Failed to delete dashboard: {str(e)}"}
