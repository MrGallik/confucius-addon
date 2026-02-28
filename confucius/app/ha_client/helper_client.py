"""
Home Assistant helper entity management via WebSocket API.
Covers input_boolean, input_number, input_text, input_select, input_datetime, input_button.
"""

import json
from typing import Dict, List, Optional

from .ws_helper import ws_connect
from .registry_client import RegistryClient


class HelperClient:
    """WebSocket client for helper entity CRUD operations."""

    def __init__(self, base_url: str, token: str):
        self.base_url = base_url
        self.token = token
        self._registry = RegistryClient(base_url, token)

    def create_helper_ws(self, helper_type: str, name: str, config: Dict) -> Dict:
        """
        Create a new helper entity via WebSocket API.

        Args:
            helper_type: Type of helper (input_button, input_boolean, input_number,
                        input_text, input_select, input_datetime)
            name: Friendly name for the helper
            config: Type-specific configuration (min, max, step, options, icon, etc.)

        Returns:
            dict: {"success": True, "entity_id": "...", "result": {...}} or
                  {"success": False, "error": "..."}
        """
        # WebSocket API for helper creation - Only storage-backed helpers supported
        # The {helper_type}/create command works for:
        # - All input_* types (button, boolean, number, text, select, datetime)
        # - timer, counter, schedule
        #
        # Other helpers (tod, min_max, threshold, group, template, etc.) require
        # configuration.yaml entries and are not supported via WebSocket API.
        try:
            ws = ws_connect(self.base_url, self.token)

            create_payload = {
                "id": 1,
                "type": f"{helper_type}/create",
                "name": name
            }
            for key, value in config.items():
                create_payload[key] = value

            ws.send(json.dumps(create_payload))
            result = json.loads(ws.recv())
            ws.close()

            if result.get("success"):
                entity_id = f"{helper_type}.{name.lower().replace(' ', '_')}"
                return {
                    "success": True,
                    "entity_id": entity_id,
                    "result": result.get("result", {})
                }
            else:
                error_info = result.get("error", {})
                error_msg = error_info.get("message", "Unknown error") if isinstance(error_info, dict) else str(error_info)
                return {"success": False, "error": error_msg}

        except Exception as e:
            return {"success": False, "error": f"Failed to create helper: {str(e)}"}

    def update_helper_ws(self, entity_id: str, updates: Dict) -> Dict:
        """
        Update existing helper via WebSocket API.

        Args:
            entity_id: Full entity ID (e.g., 'input_boolean.vacation_mode')
            updates: Fields to update (name, icon, min, max, options, etc.)

        Returns:
            dict: {"success": True, "result": {...}} or {"success": False, "error": "..."}
        """
        parts = entity_id.split('.')
        if len(parts) != 2:
            return {"success": False, "error": f"Invalid entity_id format: {entity_id}"}

        helper_type, helper_id = parts

        try:
            ws = ws_connect(self.base_url, self.token)

            # The WebSocket API requires type-specific ID field (e.g., 'input_boolean_id', not 'helper_id')
            type_specific_id_field = f"{helper_type}_id"
            update_payload = {
                "id": 1,
                "type": f"{helper_type}/update",
                type_specific_id_field: helper_id,
                **updates
            }

            ws.send(json.dumps(update_payload))
            result = json.loads(ws.recv())
            ws.close()

            if result.get("success"):
                return {
                    "success": True,
                    "entity_id": entity_id,
                    "result": result.get("result", {})
                }
            else:
                error_info = result.get("error", {})
                error_msg = error_info.get("message", "Unknown error") if isinstance(error_info, dict) else str(error_info)
                return {"success": False, "error": error_msg}

        except Exception as e:
            return {"success": False, "error": f"Failed to update helper: {str(e)}"}

    def delete_helper_ws(self, entity_id: str) -> Dict:
        """
        Delete helper via WebSocket API.

        Args:
            entity_id: Full entity ID (e.g., 'input_boolean.vacation_mode')

        Returns:
            dict: {"success": True} or {"success": False, "error": "..."}
        """
        parts = entity_id.split('.')
        if len(parts) != 2:
            return {"success": False, "error": f"Invalid entity_id format: {entity_id}"}

        helper_type, helper_id = parts

        try:
            ws = ws_connect(self.base_url, self.token)

            # The WebSocket API requires type-specific ID field (e.g., 'input_boolean_id', not 'helper_id')
            type_specific_id_field = f"{helper_type}_id"
            delete_payload = {
                "id": 1,
                "type": f"{helper_type}/delete",
                type_specific_id_field: helper_id
            }

            ws.send(json.dumps(delete_payload))
            result = json.loads(ws.recv())
            ws.close()

            if result.get("success"):
                return {"success": True, "entity_id": entity_id}
            else:
                error_info = result.get("error", {})
                error_msg = error_info.get("message", "Unknown error") if isinstance(error_info, dict) else str(error_info)
                return {"success": False, "error": error_msg}

        except Exception as e:
            return {"success": False, "error": f"Failed to delete helper: {str(e)}"}

    def list_helpers_ws(self, helper_type: Optional[str] = None) -> Dict:
        """
        List all helper entities using entity registry WebSocket.

        Args:
            helper_type: Optional filter by type (e.g., 'input_boolean')

        Returns:
            dict: {"success": True, "helpers": [...]} or {"success": False, "error": "..."}
        """
        try:
            all_entities = self._registry.get_entities()

            helper_domains = ['input_button', 'input_boolean', 'input_number',
                              'input_text', 'input_select', 'input_datetime']

            helpers = []
            for entity in all_entities:
                entity_id = entity.get('entity_id', '')
                domain = entity_id.split('.')[0] if '.' in entity_id else ''

                if domain not in helper_domains:
                    continue
                if helper_type and domain != helper_type:
                    continue

                helpers.append({
                    "entity_id": entity_id,
                    "name": entity.get('name') or entity.get('original_name', entity_id),
                    "type": domain,
                    "disabled": entity.get('disabled_by') is not None
                })

            return {
                "success": True,
                "helpers": helpers,
                "total_found": len(helpers)
            }

        except Exception as e:
            return {"success": False, "error": f"Failed to list helpers: {str(e)}"}
