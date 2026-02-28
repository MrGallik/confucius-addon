"""
Home Assistant Helper Service facade.
Routes operations to StorageHelperService or ConfigFlowService based on helper type.
"""

from typing import Dict, Optional, Any

from .helper_validators import (
    STORAGE_BACKED_TYPES, CONFIG_FLOW_TYPES, MENU_STEP_HELPERS,
    TEMPLATE_ENTITY_DOMAINS, TEMPLATE_TYPES, GROUP_TYPES, SWITCH_AS_X_TYPES,
    resolve_helper_type
)
from .storage_helper_service import StorageHelperService
from .config_flow_service import ConfigFlowService


class HelperService:
    """Facade for managing all Home Assistant helper entities."""

    # Re-export constants so callers using HelperService.STORAGE_BACKED_TYPES continue to work
    STORAGE_BACKED_TYPES = STORAGE_BACKED_TYPES
    CONFIG_FLOW_TYPES = CONFIG_FLOW_TYPES
    MENU_STEP_HELPERS = MENU_STEP_HELPERS
    TEMPLATE_ENTITY_DOMAINS = TEMPLATE_ENTITY_DOMAINS
    TEMPLATE_TYPES = TEMPLATE_TYPES
    GROUP_TYPES = GROUP_TYPES
    SWITCH_AS_X_TYPES = SWITCH_AS_X_TYPES

    def __init__(self, rest_client):
        self._storage = StorageHelperService(rest_client)
        self._flow = ConfigFlowService(rest_client)
        self.rest_client = rest_client

    def create_helper(self, helper_type: str, name: str, **config) -> Dict:
        """
        Create a new helper entity.

        Routes to storage (WebSocket) or config flow (REST) based on helper_type.

        Args:
            helper_type: Type of helper. Storage-backed: input_boolean, timer, etc.
                         Config flow: utility_meter, template_sensor, group_light, etc.
            name: Friendly name for the helper
            **config: Type-specific configuration

        Returns:
            dict: {"success": True, ...} or {"success": False, "error": "..."}
        """
        resolved = resolve_helper_type(helper_type)
        if "error" in resolved:
            return {"success": False, "error": resolved["error"]}

        if resolved["backend"] == "config_flow":
            return self._flow.create(helper_type, name, config)

        return self._storage.create(helper_type, name, config)

    def list_helpers(self, helper_type: Optional[str] = None, query: str = "") -> Dict:
        """
        List helpers with optional filtering. Includes both storage and config-flow helpers.

        Args:
            helper_type: Optional filter (e.g., 'input_boolean', 'utility_meter', 'template_sensor')
            query: Optional search query for helper names

        Returns:
            dict: {"success": True, "helpers": [...], "total_found": N}
        """
        all_helpers = []

        # Determine routing
        is_config_flow_filter = False
        config_flow_domain_filter = None

        if helper_type:
            if helper_type in CONFIG_FLOW_TYPES:
                is_config_flow_filter = True
                config_flow_domain_filter = helper_type
            else:
                for domain in MENU_STEP_HELPERS:
                    if helper_type.startswith(f"{domain}_"):
                        is_config_flow_filter = True
                        config_flow_domain_filter = domain
                        break

        # Storage-backed helpers (skip when filtering for config flow type)
        if not is_config_flow_filter:
            result = self._storage.list(helper_type, query)
            if result.get("success"):
                all_helpers.extend(result.get("helpers", []))

        # Config-flow helpers
        if helper_type is None or is_config_flow_filter:
            result = self._flow.list(config_flow_domain_filter, query)
            if result.get("success"):
                all_helpers.extend(result.get("helpers", []))

        return {
            "success": True,
            "helpers": all_helpers,
            "total_found": len(all_helpers)
        }

    def get_helper_details(self, entity_id: str) -> Dict:
        """
        Get detailed information about a specific helper.

        Args:
            entity_id: Full entity ID (e.g., 'input_boolean.vacation_mode') or
                      entry_id for config-flow helpers (26-char ULID, no dots)

        Returns:
            dict: {"success": True, "helper": {...}} or {"success": False, "error": "..."}
        """
        # Config-flow helper: ULID format (no dots, 26 chars)
        if '.' not in entity_id and len(entity_id) == 26:
            return self._flow.get_details(entity_id)

        parts = entity_id.split('.')
        if len(parts) != 2:
            return {"success": False, "error": f"Invalid entity_id format: {entity_id}"}

        domain = parts[0]
        is_storage = domain in STORAGE_BACKED_TYPES
        is_template_entity = domain in TEMPLATE_ENTITY_DOMAINS

        if not is_storage and not is_template_entity:
            return {
                "success": False,
                "error": f"Not a supported helper type: {domain}. For template helpers, use the entry_id from list_helpers or the entity_id like 'sensor.my_template'."
            }

        result = self._storage.get_details(entity_id)

        # Add hint for template entities fetched via state (not entry)
        if result.get("success") and is_template_entity and not is_storage:
            result["helper"]["is_template_entity"] = True
            result["helper"]["note"] = "This appears to be a template entity. To update or delete, use the entry_id from list_helpers."

        return result

    def update_helper(self, entity_id: str, **updates) -> Dict:
        """
        Update an existing helper's configuration.

        Args:
            entity_id: Full entity ID for storage helpers, or entry_id (26-char ULID) for config-flow
            **updates: Fields to update

        Returns:
            dict: {"success": True, ...} or {"success": False, "error": "..."}
        """
        # Config-flow helper (ULID entry_id)
        if '.' not in entity_id and len(entity_id) == 26:
            return self._flow.update(entity_id, updates)

        parts = entity_id.split('.')
        if len(parts) != 2:
            return {"success": False, "error": f"Invalid entity_id format: {entity_id}"}

        helper_type = parts[0]

        if helper_type in TEMPLATE_ENTITY_DOMAINS:
            return {
                "success": False,
                "error": f"'{entity_id}' appears to be a template entity. To update it, use the entry_id (26-char ULID) from list_helpers instead of the entity_id."
            }

        if helper_type not in STORAGE_BACKED_TYPES:
            return {"success": False, "error": f"Not a supported helper type: {helper_type}"}

        return self._storage.update(entity_id, updates)

    def delete_helper(self, entity_id: str) -> Dict:
        """
        Delete a helper entity.

        Args:
            entity_id: Full entity ID for storage helpers, or entry_id (26-char ULID) for config-flow

        Returns:
            dict: {"success": True, ...} or {"success": False, "error": "..."}
        """
        # Config-flow helper (ULID entry_id)
        if '.' not in entity_id and len(entity_id) == 26:
            return self._flow.delete(entity_id)

        parts = entity_id.split('.')
        if len(parts) != 2:
            return {"success": False, "error": f"Invalid entity_id format: {entity_id}"}

        helper_type = parts[0]

        if helper_type not in STORAGE_BACKED_TYPES:
            return {"success": False, "error": f"Not a supported helper type: {helper_type}"}

        return self._storage.delete(entity_id)

    def control_helper(self, entity_id: str, action: str, value: Any = None) -> Dict:
        """
        Control a storage-backed helper entity (set value or state).

        Args:
            entity_id: Helper entity ID
            action: Action to perform (turn_on, turn_off, set_value, etc.)
            value: Value for set_value or other value-setting actions

        Returns:
            dict: {"success": True, "new_state": "..."} or {"success": False, "error": "..."}
        """
        parts = entity_id.split('.')
        if len(parts) != 2:
            return {"success": False, "error": f"Invalid entity_id format: {entity_id}"}

        domain = parts[0]

        if domain not in STORAGE_BACKED_TYPES:
            return {"success": False, "error": f"Not a supported helper type: {domain}"}

        return self._storage.control(entity_id, action, value)
