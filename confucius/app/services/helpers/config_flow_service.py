"""
Config-flow-based helper entity management.
Handles template, group, utility_meter, and other helpers that use HA's config entry flows.
"""

import logging
from typing import Dict, Optional

from .helper_validators import (
    resolve_helper_type, validate_helper_create, validate_helper_update
)

logger = logging.getLogger(__name__)


class ConfigFlowService:
    """Manages config-flow-based helper entities (template, group, utility_meter, etc.)."""

    def __init__(self, rest_client):
        self.rest_client = rest_client

    def create(self, helper_type: str, name: str, config: Dict) -> Dict:
        """
        Create a config-flow-based helper.

        Handles both simple flows (utility_meter, derivative, etc.) and
        menu-based flows (template_sensor, group_light, switch_as_x_fan, etc.).

        Args:
            helper_type: Type, e.g. 'utility_meter' or 'template_sensor'
            name: Friendly name
            config: Type-specific configuration

        Returns:
            dict: {"success": True, "entry_id": "...", ...} or {"success": False, "error": "..."}
        """
        validation_result = validate_helper_create(helper_type, name, config)
        if not validation_result["valid"]:
            return {"success": False, "error": validation_result["error"]}

        resolved = validation_result["resolved"]
        domain = resolved["domain"]
        sub_type = resolved["sub_type"]
        full_config = {"name": name, **config}

        return self._execute_config_flow(domain, sub_type, full_config)

    def list(self, domain_filter: Optional[str] = None, query: str = "") -> Dict:
        """
        List config-flow helpers, optionally filtered by domain.

        Args:
            domain_filter: Optional domain to filter (e.g., 'template', 'utility_meter')
            query: Optional search query

        Returns:
            dict: {"success": True, "helpers": [...], "total_found": N}
        """
        domains_to_query = [domain_filter] if domain_filter else CONFIG_FLOW_TYPES
        helpers = []

        for domain in domains_to_query:
            result = self.rest_client.get_config_entries_ws(domain=domain)
            if result.get("success"):
                for entry in result.get("entries", []):
                    helpers.append({
                        "entry_id": entry.get("entry_id"),
                        "title": entry.get("title"),
                        "name": entry.get("title"),
                        "type": domain,
                        "domain": domain,
                        "state": entry.get("state"),
                        "disabled_by": entry.get("disabled_by"),
                        "is_config_flow": True
                    })

        if query:
            query_lower = query.lower()
            helpers = [
                h for h in helpers
                if query_lower in h.get("title", "").lower() or
                   query_lower in h.get("name", "").lower()
            ]

        return {"success": True, "helpers": helpers, "total_found": len(helpers)}

    def get_details(self, entry_id: str) -> Dict:
        """
        Get detailed information about a config-flow helper by entry_id.

        Args:
            entry_id: The config entry ID (26-char ULID)

        Returns:
            dict: {"success": True, "helper": {...}} or {"success": False, "error": "..."}
        """
        result = self.rest_client.get_config_entry_ws(entry_id)

        if not result.get("success"):
            return result

        entry = result.get("entry", {})
        return {
            "success": True,
            "helper": {
                "entry_id": entry.get("entry_id"),
                "title": entry.get("title"),
                "domain": entry.get("domain"),
                "state": entry.get("state"),
                "disabled_by": entry.get("disabled_by"),
                "options": entry.get("options", {}),
                "pref_disable_new_entities": entry.get("pref_disable_new_entities"),
                "pref_disable_polling": entry.get("pref_disable_polling")
            }
        }

    def update(self, entry_id: str, updates: Dict) -> Dict:
        """
        Update a config-flow helper using Home Assistant's options flow.
        Works for any config-flow helper type (template, group, utility_meter, derivative, etc.).

        Args:
            entry_id: The config entry ID
            updates: Fields to update

        Returns:
            dict: {"success": True, ...} or {"success": False, "error": "..."}
        """
        validation_result = validate_helper_update(entry_id, updates)
        if not validation_result["valid"]:
            return {"success": False, "error": validation_result["error"]}

        flow_id = None
        try:
            result = self.rest_client.start_options_flow(entry_id)

            if result.get("type") not in ["form", "menu"]:
                return {"success": False, "error": f"Unexpected options flow type: {result.get('type')}"}

            flow_id = result["flow_id"]

            for _ in range(10):
                if result.get("type") == "create_entry":
                    return {
                        "success": True,
                        "entry_id": entry_id,
                        "message": f"Updated config-flow helper: {entry_id}"
                    }
                elif result.get("type") == "abort":
                    reason = result.get("reason", "Unknown reason")
                    return {"success": False, "error": f"Options flow aborted: {reason}"}
                elif result.get("type") == "form":
                    # Merge schema defaults with provided updates
                    data_schema = result.get("data_schema", [])
                    current_values = {
                        f["name"]: f["default"]
                        for f in data_schema
                        if f.get("name") and "default" in f
                    }
                    result = self.rest_client.submit_options_flow_step(
                        flow_id, {**current_values, **updates}
                    )
                elif result.get("type") == "menu":
                    menu_options = result.get("menu_options", [])
                    if menu_options:
                        result = self.rest_client.submit_options_flow_step(
                            flow_id, {"next_step_id": menu_options[0]}
                        )
                    else:
                        return {"success": False, "error": "Options flow menu has no options"}
                else:
                    return {"success": False, "error": f"Unknown options flow type: {result.get('type')}"}

            return {"success": False, "error": "Max options flow iterations exceeded"}

        except Exception as e:
            if flow_id:
                try:
                    self.rest_client.abort_options_flow(flow_id)
                except Exception:
                    pass
            return {"success": False, "error": f"Failed to update template helper: {str(e)}"}

    def delete(self, entry_id: str) -> Dict:
        """
        Delete a config-flow helper.

        Note: Not currently supported due to HA Supervisor API limitations (no DELETE proxy).

        Returns:
            dict: {"success": False, "error": "..."} — always unsupported
        """
        return {
            "success": False,
            "error": (
                "Deleting config flow helpers (template, group, utility_meter, etc.) is not currently supported. "
                "The Home Assistant Supervisor API does not allow DELETE requests through its proxy. "
                "Please delete this helper manually through the Home Assistant UI: "
                "Settings → Devices & Services → Helpers → find the helper and click the trash icon."
            )
        }

    def _execute_config_flow(self, domain: str, sub_type: Optional[str], config: Dict) -> Dict:
        """
        Execute a config entry flow for any helper type.

        Handles menu steps, form steps, and result/abort handling.
        """
        flow_id = None
        try:
            result = self.rest_client.start_config_flow(domain)
            flow_id = result.get("flow_id")

            if not flow_id:
                return {"success": False, "error": f"Failed to start config flow for {domain}"}

            # Handle initial menu step
            if result.get("type") == "menu":
                if not sub_type:
                    menu_options = result.get("menu_options", [])
                    try:
                        self.rest_client.abort_config_flow(flow_id)
                    except Exception:
                        pass
                    return {
                        "success": False,
                        "error": f"Helper type '{domain}' requires a sub-type. Use '{domain}_<subtype>' format. Available: {', '.join(menu_options)}"
                    }
                result = self.rest_client.submit_config_flow_step(
                    flow_id, {"next_step_id": sub_type}
                )

            for _ in range(10):
                if result.get("type") == "create_entry":
                    return {
                        "success": True,
                        "entry_id": result["result"]["entry_id"],
                        "title": result["result"].get("title"),
                        "domain": domain,
                        "sub_type": sub_type,
                        "message": f"Created {domain}{('_' + sub_type) if sub_type else ''}: {config.get('name')}"
                    }
                elif result.get("type") == "abort":
                    reason = result.get("reason", "Unknown reason")
                    description = result.get("description_placeholders", {})
                    error_msg = f"Config flow aborted: {reason}"
                    if description:
                        error_msg += f" ({description})"
                    return {"success": False, "error": error_msg}
                elif result.get("type") == "form":
                    if result.get("errors"):
                        errors = result.get("errors", {})
                        data_schema = result.get("data_schema", [])
                        expected_fields = [f.get("name") for f in data_schema if f.get("name")]
                        error_msg = f"Config flow validation failed. Errors: {errors}"
                        if expected_fields:
                            error_msg += f". Expected fields: {', '.join(expected_fields)}"
                        return {"success": False, "error": error_msg}

                    data_schema = result.get("data_schema", [])
                    expected_fields = [f.get("name") for f in data_schema if f.get("name")]
                    step_config = {k: v for k, v in config.items() if k in expected_fields} if expected_fields else config

                    logger.info(f"Config flow {domain} form step. Expected: {expected_fields}, Submitting: {list(step_config.keys())}")
                    result = self.rest_client.submit_config_flow_step(flow_id, step_config)
                elif result.get("type") == "menu":
                    menu_options = result.get("menu_options", [])
                    return {
                        "success": False,
                        "error": f"Unexpected menu step. Options: {', '.join(menu_options)}"
                    }
                else:
                    return {"success": False, "error": f"Unknown flow type: {result.get('type')}"}

            return {"success": False, "error": "Max flow iterations exceeded"}

        except Exception as e:
            if flow_id:
                try:
                    self.rest_client.abort_config_flow(flow_id)
                except Exception:
                    pass
            return {"success": False, "error": f"Config flow failed: {str(e)}"}

