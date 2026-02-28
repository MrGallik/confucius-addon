"""
Storage-backed helper entity management.
Handles input_*, timer, counter, schedule helpers via WebSocket API.
"""

from typing import Dict, Optional, Any

from .helper_validators import STORAGE_BACKED_TYPES, validate_helper_create, validate_helper_update


class StorageHelperService:
    """Manages storage-backed helper entities (input_*, timer, counter, schedule)."""

    def __init__(self, rest_client):
        self.rest_client = rest_client

    def create(self, helper_type: str, name: str, config: Dict) -> Dict:
        """
        Create a storage-backed helper entity via WebSocket API.

        Args:
            helper_type: One of STORAGE_BACKED_TYPES
            name: Friendly name for the helper
            config: Type-specific configuration

        Returns:
            dict: {"success": True, "entity_id": "...", ...} or {"success": False, "error": "..."}
        """
        validation_result = validate_helper_create(helper_type, name, config)
        if not validation_result["valid"]:
            return {"success": False, "error": validation_result["error"]}

        # Check for duplicates
        list_result = self.rest_client.list_helpers_ws(helper_type)
        if list_result.get("success"):
            entity_id_candidate = f"{helper_type}.{name.lower().replace(' ', '_')}"
            for helper in list_result.get("helpers", []):
                if helper.get("entity_id") == entity_id_candidate:
                    return {
                        "success": False,
                        "error": f"Helper with name '{name}' already exists as {entity_id_candidate}"
                    }

        # Create helper via WebSocket
        result = self.rest_client.create_helper_ws(helper_type, name, config)

        if result.get("success"):
            entity_id = result.get("entity_id")
            try:
                states = self.rest_client.get_states(entity_id)
                if states and len(states) > 0:
                    return {
                        "success": True,
                        "message": f"Created {helper_type} helper: {name}",
                        "entity_id": entity_id,
                        "state": states[0].get("state")
                    }
            except Exception:
                pass
            return {
                "success": True,
                "message": f"Created {helper_type} helper: {name}",
                "entity_id": entity_id
            }
        else:
            return result

    def list(self, helper_type: Optional[str] = None, query: str = "") -> Dict:
        """
        List storage-backed helpers with optional filtering and state enrichment.

        Args:
            helper_type: Optional filter by storage type (e.g., 'input_boolean')
            query: Optional search query for helper names

        Returns:
            dict: {"success": True, "helpers": [...], "total_found": N}
        """
        storage_type = helper_type if helper_type in STORAGE_BACKED_TYPES else None
        list_result = self.rest_client.list_helpers_ws(storage_type)

        if not list_result.get("success"):
            return list_result

        helpers = list_result.get("helpers", [])

        # Enrich with current state
        for helper in helpers:
            entity_id = helper.get("entity_id")
            try:
                states = self.rest_client.get_states(entity_id)
                if states and len(states) > 0:
                    helper["state"] = states[0].get("state")
                    helper["attributes"] = states[0].get("attributes", {})
            except Exception:
                pass

        if query:
            query_lower = query.lower()
            helpers = [
                h for h in helpers
                if query_lower in h.get("entity_id", "").lower() or
                   query_lower in h.get("name", "").lower()
            ]

        return {"success": True, "helpers": helpers, "total_found": len(helpers)}

    def get_details(self, entity_id: str) -> Dict:
        """
        Get detailed information about a storage-backed helper.

        Args:
            entity_id: Full entity ID (e.g., 'input_boolean.vacation_mode')

        Returns:
            dict: {"success": True, "helper": {...}} or {"success": False, "error": "..."}
        """
        try:
            states = self.rest_client.get_states(entity_id)
            if not states or len(states) == 0:
                return {"success": False, "error": f"Helper not found: {entity_id}"}

            state_data = states[0]
            domain = entity_id.split('.')[0]

            return {
                "success": True,
                "helper": {
                    "entity_id": entity_id,
                    "type": domain,
                    "name": state_data.get("attributes", {}).get("friendly_name", entity_id),
                    "state": state_data.get("state"),
                    "attributes": state_data.get("attributes", {}),
                    "last_changed": state_data.get("last_changed"),
                    "last_updated": state_data.get("last_updated")
                }
            }
        except Exception as e:
            return {"success": False, "error": f"Failed to get helper details: {str(e)}"}

    def update(self, entity_id: str, updates: Dict) -> Dict:
        """
        Update an existing storage-backed helper's configuration.

        Args:
            entity_id: Full entity ID (e.g., 'input_boolean.vacation_mode')
            updates: Fields to update

        Returns:
            dict: {"success": True, ...} or {"success": False, "error": "..."}
        """
        validation_result = validate_helper_update(entity_id, updates)
        if not validation_result["valid"]:
            return {"success": False, "error": validation_result["error"]}

        helper_type = entity_id.split('.')[0]

        # HA's WebSocket update API is a full replace, not a patch — it requires
        # 'name' (and fields like min/max for input_number) even when not changing them.
        # Fetch current state and merge so callers only need to pass what changed.
        current_name = None
        current_attrs = {}
        try:
            states = self.rest_client.get_states(entity_id)
            if states and len(states) > 0:
                current_attrs = states[0].get("attributes", {})
                current_name = current_attrs.get("friendly_name")
        except Exception:
            pass

        merged = {}
        if current_name:
            merged["name"] = current_name
        # Carry over fields HA requires that may not be in the caller's updates
        for field in ("min", "max"):
            if field in current_attrs and field not in updates:
                merged[field] = current_attrs[field]
        merged.update(updates)

        result = self.rest_client.update_helper_ws(entity_id, merged)

        if result.get("success"):
            return {
                "success": True,
                "message": f"Updated helper: {entity_id}",
                "entity_id": entity_id
            }
        return result

    def delete(self, entity_id: str) -> Dict:
        """
        Delete a storage-backed helper entity.

        Args:
            entity_id: Full entity ID (e.g., 'input_boolean.vacation_mode')

        Returns:
            dict: {"success": True, ...} or {"success": False, "error": "..."}
        """
        result = self.rest_client.delete_helper_ws(entity_id)

        if result.get("success"):
            return {
                "success": True,
                "message": f"Deleted helper: {entity_id}",
                "entity_id": entity_id
            }
        return result

    def control(self, entity_id: str, action: str, value: Any = None) -> Dict:
        """
        Control a storage-backed helper entity (set its value or state).

        Args:
            entity_id: Helper entity ID
            action: Action to perform (turn_on, turn_off, toggle, set_value, etc.)
            value: Value for set_value or other value-setting actions

        Returns:
            dict: {"success": True, "new_state": "..."} or {"success": False, "error": "..."}
        """
        parts = entity_id.split('.')
        if len(parts) != 2:
            return {"success": False, "error": f"Invalid entity_id format: {entity_id}"}

        domain = parts[0]

        service_map = {
            'input_button': {'press': 'press'},
            'input_boolean': {'turn_on': 'turn_on', 'turn_off': 'turn_off', 'toggle': 'toggle'},
            'input_number': {'set_value': 'set_value', 'increment': 'increment', 'decrement': 'decrement'},
            'input_text': {'set_value': 'set_value'},
            'input_select': {
                'select_option': 'select_option',
                'select_next': 'select_next',
                'select_previous': 'select_previous'
            },
            'input_datetime': {'set_datetime': 'set_datetime'},
            'timer': {'start': 'start', 'pause': 'pause', 'cancel': 'cancel', 'finish': 'finish'},
            'counter': {
                'increment': 'increment',
                'decrement': 'decrement',
                'reset': 'reset',
                'set_value': 'set_value'
            }
            # Note: schedule has no control services (state-based helper)
        }

        if domain == 'schedule':
            return {"success": False, "error": "Schedule helpers don't have control services (they are state-based)"}

        if domain not in service_map:
            return {"success": False, "error": f"Not a helper entity: {domain}"}

        if action not in service_map[domain]:
            valid_actions = ', '.join(service_map[domain].keys())
            return {
                "success": False,
                "error": f"Invalid action '{action}' for {domain}. Valid actions: {valid_actions}"
            }

        service = service_map[domain][action]
        service_data = {}

        if action in ['set_value', 'select_option', 'set_datetime']:
            if value is None:
                return {"success": False, "error": f"Action '{action}' requires a value parameter"}
            service_data['value'] = value

        try:
            self.rest_client.call_service(
                domain=domain,
                service=service,
                entity_id=entity_id,
                service_data=service_data if service_data else None
            )

            states = self.rest_client.get_states(entity_id)
            new_state = states[0].get("state") if states and len(states) > 0 else "unknown"

            return {
                "success": True,
                "message": f"Successfully executed {action} on {entity_id}",
                "entity_id": entity_id,
                "new_state": new_state
            }

        except Exception as e:
            return {"success": False, "error": f"Failed to control helper: {str(e)}"}
