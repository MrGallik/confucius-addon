"""
Home Assistant config entry flow management via REST and WebSocket API.
Used for creating and managing config-flow-based helpers (template, group, threshold, etc.).
"""

import requests
import json
from typing import Dict, Optional

from .ws_helper import ws_connect


def _extract_error(result: dict) -> str:
    error_info = result.get("error", {})
    return error_info.get("message", "Unknown error") if isinstance(error_info, dict) else str(error_info)


class ConfigFlowClient:
    """REST + WebSocket client for config entry flows and options flows."""

    def __init__(self, base_url: str, headers: dict, token: str):
        self.base_url = base_url
        self.headers = headers
        self.token = token

    # ==================== Config Entry Flows (REST) ====================

    def start_config_flow(self, handler: str, show_advanced: bool = False) -> Dict:
        """
        Start a config entry flow for creating helpers via config flows.

        This is used for helpers like template, group, threshold, etc. that
        use Home Assistant's config entry system rather than direct WebSocket commands.

        Args:
            handler: Integration/handler name (e.g., 'template', 'group', 'threshold')
            show_advanced: Whether to show advanced options

        Returns:
            dict: Flow state with type, flow_id, and step information
        """
        url = f"{self.base_url}/config/config_entries/flow"
        payload = {"handler": handler, "show_advanced_options": show_advanced}
        response = requests.post(url, json=payload, headers=self.headers)
        response.raise_for_status()
        return response.json()

    def get_config_flow(self, flow_id: str) -> Dict:
        """
        Get current state of a config entry flow.

        Args:
            flow_id: The flow ID returned from start_config_flow

        Returns:
            dict: Current flow state
        """
        url = f"{self.base_url}/config/config_entries/flow/{flow_id}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()

    def submit_config_flow_step(self, flow_id: str, user_input: Dict) -> Dict:
        """
        Submit data to a config entry flow step.

        For menu steps, use {"next_step_id": "step_name"}.
        For form steps, submit the configuration dictionary.

        Args:
            flow_id: The flow ID
            user_input: User input for this step

        Returns:
            dict: Next flow state (form, menu, create_entry, or abort)
        """
        url = f"{self.base_url}/config/config_entries/flow/{flow_id}"
        response = requests.post(url, json=user_input, headers=self.headers)

        try:
            result = response.json()
        except requests.exceptions.JSONDecodeError:
            response.raise_for_status()
            return {}

        if not response.ok:
            # If it's a form response with errors, return it so the caller can handle it
            if result.get("type") == "form" and result.get("errors"):
                return result
            if "message" in result:
                raise ValueError(f"Config flow error: {result['message']}")
            elif "errors" in result:
                raise ValueError(f"Config flow validation errors: {result['errors']}")
            else:
                raise ValueError(f"Config flow error (status {response.status_code}): {result}")

        return result

    def abort_config_flow(self, flow_id: str) -> Dict:
        """
        Abort a config entry flow.

        Args:
            flow_id: The flow ID to abort

        Returns:
            dict: {"success": True} or error
        """
        url = f"{self.base_url}/config/config_entries/flow/{flow_id}"
        response = requests.delete(url, headers=self.headers)
        response.raise_for_status()
        return {"success": True}

    def delete_config_entry(self, entry_id: str) -> Dict:
        """
        Delete a config entry via REST API (used for deleting config flow-based helpers).

        Note: The supervisor proxy blocks DELETE requests, so we use POST with
        _METHOD attribute as a workaround per HA Supervisor API docs.
        See: https://developers.home-assistant.io/docs/api/supervisor/endpoints/

        Args:
            entry_id: The config entry ID to delete

        Returns:
            dict: {"require_restart": bool}
        """
        url = f"{self.base_url}/config/config_entries/entry/{entry_id}"
        payload = {"_METHOD": "DELETE"}
        response = requests.post(url, json=payload, headers=self.headers)
        response.raise_for_status()
        return response.json()

    def reload_config_entry(self, entry_id: str) -> Dict:
        """
        Reload a config entry.

        Args:
            entry_id: The config entry ID to reload

        Returns:
            dict: Reload result
        """
        url = f"{self.base_url}/config/config_entries/entry/{entry_id}/reload"
        response = requests.post(url, headers=self.headers)
        response.raise_for_status()
        return response.json()

    # ==================== Options Flows (REST) ====================

    def start_options_flow(self, entry_id: str) -> Dict:
        """
        Start an options flow to reconfigure an existing config entry.

        Args:
            entry_id: The config entry ID to reconfigure

        Returns:
            dict: Flow state with type, flow_id, and step information
        """
        url = f"{self.base_url}/config/config_entries/options/flow"
        payload = {"handler": entry_id}
        response = requests.post(url, json=payload, headers=self.headers)
        response.raise_for_status()
        return response.json()

    def submit_options_flow_step(self, flow_id: str, user_input: Dict) -> Dict:
        """
        Submit data to an options flow step.

        Args:
            flow_id: The options flow ID
            user_input: User input for this step

        Returns:
            dict: Next flow state (form, create_entry, or abort)
        """
        url = f"{self.base_url}/config/config_entries/options/flow/{flow_id}"
        response = requests.post(url, json=user_input, headers=self.headers)
        response.raise_for_status()
        return response.json()

    def abort_options_flow(self, flow_id: str) -> Dict:
        """
        Abort an options flow.

        Args:
            flow_id: The options flow ID to abort

        Returns:
            dict: {"success": True} or error
        """
        url = f"{self.base_url}/config/config_entries/options/flow/{flow_id}"
        response = requests.delete(url, headers=self.headers)
        response.raise_for_status()
        return {"success": True}

    # ==================== Config Entry Queries (WebSocket) ====================

    def get_config_entries_ws(self, domain: Optional[str] = None) -> Dict:
        """
        Get config entries via WebSocket, optionally filtered by domain.

        Args:
            domain: Optional domain filter (e.g., 'template', 'group')

        Returns:
            dict: {"success": True, "entries": [...]} or {"success": False, "error": "..."}
        """
        try:
            ws = ws_connect(self.base_url, self.token)

            payload = {"id": 1, "type": "config_entries/get"}
            if domain:
                payload["domain"] = domain

            ws.send(json.dumps(payload))
            result = json.loads(ws.recv())
            ws.close()

            if result.get("success"):
                return {"success": True, "entries": result.get("result", [])}
            return {"success": False, "error": _extract_error(result)}

        except Exception as e:
            return {"success": False, "error": f"Failed to get config entries: {str(e)}"}

    def get_config_entry_ws(self, entry_id: str) -> Dict:
        """
        Get a single config entry via WebSocket.

        Args:
            entry_id: The config entry ID

        Returns:
            dict: {"success": True, "entry": {...}} or {"success": False, "error": "..."}
        """
        try:
            ws = ws_connect(self.base_url, self.token)

            ws.send(json.dumps({"id": 1, "type": "config_entries/get_single", "entry_id": entry_id}))
            result = json.loads(ws.recv())
            ws.close()

            if result.get("success"):
                return {"success": True, "entry": result.get("result", {})}
            return {"success": False, "error": _extract_error(result)}

        except Exception as e:
            return {"success": False, "error": f"Failed to get config entry: {str(e)}"}
