"""
Home Assistant Automation Service.
Handles automation discovery, template rendering, and automation CRUD operations.
"""

import re
import time
import uuid
from typing import Dict, Optional, List, Any


class AutomationService:
    """Service for managing Home Assistant automations"""

    def __init__(self, rest_client):
        self.rest_client = rest_client

    def list_services(self, domain: Optional[str] = None) -> Dict:
        """
        List available services, optionally filtered by domain.

        Args:
            domain: Optional domain to filter (e.g., 'light', 'switch', 'automation')

        Returns:
            dict: {"success": True, "services": {...}} or {"success": False, "error": "..."}
        """
        try:
            services = self.rest_client.get_services()

            if domain:
                # Filter to specific domain
                if domain in services:
                    # Format service info for readability
                    domain_services = services[domain]
                    formatted_services = {}
                    for service_name, service_info in domain_services.items():
                        formatted_services[service_name] = {
                            "description": service_info.get("description", ""),
                            "fields": list(service_info.get("fields", {}).keys())
                        }
                    return {
                        "success": True,
                        "domain": domain,
                        "services": formatted_services,
                        "total_services": len(formatted_services)
                    }
                else:
                    return {
                        "success": False,
                        "error": f"Domain '{domain}' not found. Use list_services() without domain to see all available domains."
                    }
            else:
                # Return all domains with service names (summarized to avoid huge response)
                summary = {}
                for d, s in services.items():
                    summary[d] = list(s.keys())
                return {
                    "success": True,
                    "domains": summary,
                    "total_domains": len(summary),
                    "message": "Use list_services(domain='domain_name') to get details for a specific domain"
                }
        except Exception as e:
            return {"success": False, "error": f"Failed to list services: {str(e)}"}

    def render_template(self, template: str) -> Dict:
        """
        Render a Jinja2 template using Home Assistant.

        Args:
            template: Jinja2 template string to render (e.g., "{{ states('sensor.temp') }}")

        Returns:
            dict: {"success": True, "result": "..."} or {"success": False, "error": "..."}
        """
        if not template or not isinstance(template, str):
            return {"success": False, "error": "Template is required and must be a string"}

        # Basic validation - template should contain {{ }} for expressions
        if "{{" not in template and "{%" not in template:
            return {
                "success": False,
                "error": "Template must contain Jinja2 expressions ({{ }}) or statements ({% %})"
            }

        try:
            result = self.rest_client.render_template(template)
            return {
                "success": True,
                "template": template,
                "result": result
            }
        except Exception as e:
            error_msg = str(e)
            # Try to extract useful error info
            if "TemplateError" in error_msg or "UndefinedError" in error_msg:
                return {
                    "success": False,
                    "error": f"Template error: {error_msg}",
                    "hint": "Check entity IDs, function names, and Jinja2 syntax"
                }
            return {"success": False, "error": f"Failed to render template: {error_msg}"}

    def list_automations(self, query: str = "") -> Dict:
        """
        List all automations with optional search filter.

        Args:
            query: Optional search query to filter by name/alias

        Returns:
            dict: {"success": True, "automations": [...]} or {"success": False, "error": "..."}
        """
        try:
            # Get all states and filter for automation domain
            states = self.rest_client.get_states()
            automations = [
                s for s in states
                if s.get('entity_id', '').startswith('automation.')
            ]

            # Apply search filter if provided
            if query:
                query_lower = query.lower()
                automations = [
                    a for a in automations
                    if query_lower in a.get('entity_id', '').lower() or
                       query_lower in a.get('attributes', {}).get('friendly_name', '').lower()
                ]

            # Format response
            result = []
            for auto in automations:
                entity_id = auto.get('entity_id', '')
                attrs = auto.get('attributes', {})
                internal_id = attrs.get('id') or entity_id.replace('automation.', '')
                
                result.append({
                    "entity_id": entity_id,
                    "id": internal_id,
                    "alias": attrs.get('friendly_name', ''),
                    "state": auto.get('state'),  # on/off - whether automation is enabled
                    "last_triggered": attrs.get('last_triggered'),
                    "mode": attrs.get('mode', 'single'),
                    "current": attrs.get('current', 0)  # Number of running instances
                })

            return {
                "success": True,
                "automations": result,
                "total_found": len(result)
            }
        except Exception as e:
            return {"success": False, "error": f"Failed to list automations: {str(e)}"}

    def get_automation_details(self, automation_id: str) -> Dict:
        """
        Get full automation configuration.

        Args:
            automation_id: Automation ID (without 'automation.' prefix) or full entity_id

        Returns:
            dict: {"success": True, "config": {...}} or {"success": False, "error": "..."}
        """
        if not automation_id:
            return {"success": False, "error": "automation_id is required"}

        original_id = automation_id

        # Helper to find numerical ID and real entity_id from state
        def resolve_from_state(entity_id_to_check: str) -> tuple[Optional[str], Optional[str]]:
            """Returns (numerical_id, real_entity_id) from state attributes."""
            try:
                states = self.rest_client.get_states(entity_id_to_check)
                if states and len(states) > 0:
                    state = states[0]
                    real_entity_id = state.get('entity_id')
                    attrs = state.get('attributes', {})
                    numerical_id = str(attrs['id']) if 'id' in attrs else None
                    return (numerical_id, real_entity_id)
            except Exception:
                pass
            return (None, None)

        # Logic to determine the correct config ID and real entity_id
        resolved_id = None
        real_entity_id = None

        # Case 1: Input looks like an entity_id (starts with automation.)
        if automation_id.startswith('automation.'):
            resolved_id, real_entity_id = resolve_from_state(automation_id)
            if not resolved_id:
                # If lookup failed, maybe the ID *is* just the slug part (legacy behavior)
                resolved_id = automation_id.replace('automation.', '')
                real_entity_id = automation_id

        # Case 2: Input might be the slug (e.g. "staircase_light") without prefix
        elif not automation_id.isdigit():
            resolved_id, real_entity_id = resolve_from_state(f"automation.{automation_id}")
            if not real_entity_id:
                real_entity_id = f"automation.{automation_id}"

        # Case 3: Input is numerical ID - need to find the real entity_id
        else:
            # Search all automations to find the one with this numerical ID
            try:
                states = self.rest_client.get_states()
                for state in states:
                    eid = state.get('entity_id', '')
                    if eid.startswith('automation.'):
                        attrs = state.get('attributes', {})
                        if str(attrs.get('id', '')) == automation_id:
                            resolved_id = automation_id
                            real_entity_id = eid
                            break
            except Exception:
                pass

        # Case 4: If still no resolved_id, assume the input IS the id
        if not resolved_id:
            resolved_id = automation_id
        if not real_entity_id:
            real_entity_id = f"automation.{automation_id}"

        try:
            config = self.rest_client.get_automation_config(resolved_id)
            return {
                "success": True,
                "automation_id": resolved_id,
                "entity_id": real_entity_id,
                "config": config
            }
        except Exception as e:
            error_msg = str(e)
            if "404" in error_msg or "Not Found" in error_msg:
                return {
                    "success": False,
                    "error": f"Automation '{automation_id}' not found. Use list_automations() to see available automations."
                }
            return {"success": False, "error": f"Failed to get automation config: {error_msg}"}

    def _generate_id(self, alias: str) -> str:
        """Generate a slugified ID from the alias."""
        # Remove special characters, keep only alphanumeric and spaces/hyphens
        slug = re.sub(r"[^a-zA-Z0-9\s\-]", "", alias)
        # Convert to lowercase, replace spaces and hyphens with underscores
        slug = slug.lower().strip().replace(' ', '_').replace('-', '_')
        # Remove consecutive underscores
        slug = re.sub(r'_+', '_', slug)
        # Remove leading/trailing underscores
        slug = slug.strip('_')
        return slug or "automation"

    # Valid top-level keys that identify an action type in HA automations
    _VALID_ACTION_KEYS = frozenset({
        'service', 'action', 'choose', 'repeat', 'if', 'delay',
        'wait_template', 'wait_for_trigger', 'variables',
        'event', 'stop', 'parallel', 'sequence', 'device_id',
    })

    def _validate_automation_config(self, **kwargs) -> Optional[str]:
        """
        Validate automation configuration.
        Returns error string if invalid, None if valid.

        Note: HA API uses 'triggers'/'actions' (plural) but tool schema uses
        'trigger'/'action' (singular). We accept both.
        """
        # Accept both singular and plural keys (HA API returns plural)
        triggers = kwargs.get('trigger') or kwargs.get('triggers') or []
        actions = kwargs.get('action') or kwargs.get('actions') or []
        conditions = kwargs.get('condition') or kwargs.get('conditions') or []

        if not isinstance(triggers, list) or len(triggers) == 0:
            return "Triggers must be a non-empty list of trigger objects"

        if not isinstance(actions, list) or len(actions) == 0:
            return "Actions must be a non-empty list of action objects"

        # Validate each trigger
        for i, t in enumerate(triggers):
            if not isinstance(t, dict):
                return (
                    f"Trigger at index {i} must be an object/dict, got {type(t).__name__}: {repr(t)[:100]}. "
                    f"Triggers must be objects like {{'platform': 'state', 'entity_id': '...', 'to': '...'}}."
                )
            if 'platform' not in t:
                return (
                    f"Trigger at index {i} is missing the required 'platform' key. "
                    f"Example: {{'platform': 'state', 'entity_id': 'light.living_room', 'to': 'on'}}. "
                    f"Do NOT use 'service' in triggers — 'service' belongs in actions."
                )

        # Validate each action
        for i, a in enumerate(actions):
            if not isinstance(a, dict):
                return (
                    f"Action at index {i} must be an object/dict, got {type(a).__name__}: {repr(a)[:100]}. "
                    f"Actions must ONLY contain objects like {{'service': '...', 'target': {{...}}}} or {{'choose': [...]}}. "
                    f"Do NOT include strings like 'mode' or 'description' in action[] - pass them as separate parameters."
                )
            if not any(key in a for key in self._VALID_ACTION_KEYS):
                return (
                    f"Action at index {i} has no recognized action key. "
                    f"Actions must include one of: 'service', 'choose', 'repeat', 'if', 'delay', "
                    f"'wait_template', 'wait_for_trigger', 'event', 'stop', 'parallel', or 'sequence'. "
                    f"Got keys: {list(a.keys())}"
                )

        # Validate conditions (optional, but if present must be a list of dicts)
        if conditions:
            if not isinstance(conditions, list):
                return "Conditions must be a list of condition objects"
            for i, c in enumerate(conditions):
                if not isinstance(c, dict):
                    return (
                        f"Condition at index {i} must be an object/dict, got {type(c).__name__}: {repr(c)[:100]}."
                    )

        mode = kwargs.get('mode')
        if mode and mode not in ['single', 'restart', 'queued', 'parallel']:
            return f"Invalid mode: {mode}. Must be one of: single, restart, queued, parallel"

        return None

    def create_automation(self, alias: str, trigger: List[Dict], action: List[Dict],
                          condition: List[Dict] = None, mode: str = 'single',
                          description: str = "") -> Dict:
        """
        Create a new automation.

        Args:
            alias: Friendly name
            trigger: List of trigger objects (also accepts 'triggers' plural via normalization)
            action: List of action objects (also accepts 'actions' plural via normalization)
            condition: Optional list of conditions
            mode: Execution mode (single, restart, queued, parallel)
            description: Optional description
        """
        try:
            # Normalize plural keys that the AI might send (triggers → trigger, actions → action)
            normalized = self._normalize_config_keys({
                'trigger': trigger,
                'action': action,
                'condition': condition,
            })
            trigger = normalized.get('trigger', trigger)
            action = normalized.get('action', action)
            condition = normalized.get('condition', condition)

            # 1. Generate ID
            automation_id = self._generate_id(alias)

            # Check existence; if the ID is already taken, append a short random suffix
            try:
                self.rest_client.get_automation_config(automation_id)
                # If no exception, automation already exists — append a random hex suffix
                automation_id = f"{automation_id}_{uuid.uuid4().hex[:6]}"
            except Exception:
                # Not found — safe to use this ID
                pass

            # 2. Build config
            config = {
                "alias": alias,
                "trigger": trigger,
                "action": action,
                "mode": mode,
            }
            if condition:
                config["condition"] = condition
            if description:
                config["description"] = description

            # 3. Validate
            error = self._validate_automation_config(**config)
            if error:
                return {"success": False, "error": error}

            # 4. Create
            result = self.rest_client.create_automation(automation_id, config)
            return {
                "success": True,
                "message": f"Automation '{alias}' created successfully",
                "entity_id": f"automation.{automation_id}",
                "id": automation_id,
                "config": result,
            }
        except Exception as e:
            return {"success": False, "error": f"Failed to create automation: {str(e)}"}

    def _normalize_config_keys(self, config: Dict) -> Dict:
        """
        Normalize config keys between HA API formats.
        HA GET returns 'triggers'/'actions' (plural)
        HA POST expects 'trigger'/'action' (singular)
        """
        normalized = config.copy()

        # Convert plural to singular for writing
        if 'triggers' in normalized:
            normalized['trigger'] = normalized.pop('triggers')
        if 'actions' in normalized:
            normalized['action'] = normalized.pop('actions')
        if 'conditions' in normalized:
            normalized['condition'] = normalized.pop('conditions')

        return normalized

    def update_automation(self, automation_id: str, **kwargs) -> Dict:
        """
        Update an existing automation.
        """
        import logging
        logger = logging.getLogger(__name__)

        try:
            # Resolve ID first (to handle entity_id or slug)
            details = self.get_automation_details(automation_id)
            if not details.get("success"):
                return details

            real_id = details.get("automation_id")
            current_config = details.get("config", {})

            logger.info(f"Current config keys: {list(current_config.keys())}")
            logger.info(f"Update kwargs keys: {list(kwargs.keys())}")

            # Normalize keys from HA format (plural) to write format (singular)
            current_config = self._normalize_config_keys(current_config)

            # Normalize kwargs as well (AI might send either format)
            kwargs = self._normalize_config_keys(kwargs)

            # Merge updates - current_config from HA, then apply kwargs on top
            new_config = current_config.copy()
            new_config.update(kwargs)

            # Remove system/read-only fields if present
            new_config.pop("id", None)

            logger.info(f"Merged config keys: {list(new_config.keys())}")
            logger.info(f"Trigger in merged: {new_config.get('trigger')}")

            # Validate
            error = self._validate_automation_config(**new_config)
            if error:
                logger.error(f"Validation failed: {error}")
                logger.error(f"Config that failed validation: {new_config}")
                return {"success": False, "error": error}

            # Update
            result = self.rest_client.update_automation(real_id, new_config)
            return {
                "success": True,
                "message": "Automation updated successfully",
                "entity_id": f"automation.{real_id}",
                "config": result
            }
        except Exception as e:
            return {"success": False, "error": f"Failed to update automation: {str(e)}"}

    def delete_automation(self, automation_id: str) -> Dict:
        """
        Delete an automation via direct YAML manipulation.

        Note: Home Assistant REST API does not support DELETE for automations.
        Deletion is performed by modifying automations.yaml directly.

        Args:
            automation_id: Can be entity_id (automation.xxx), slug, or numerical ID
        """
        try:
            # First try to resolve the ID to get more info for better error messages
            details = self.get_automation_details(automation_id)

            # Determine the best ID to use for deletion
            # The YAML manager can handle entity_id, slug, or numerical ID
            if details.get("success"):
                # Use the numerical ID if available (most reliable for YAML matching)
                config = details.get("config", {})
                delete_id = str(config.get("id", "")) or automation_id
            else:
                # If we can't resolve details, try with the original ID
                # The YAML manager will handle the lookup
                delete_id = automation_id

            # Perform deletion via YAML manipulation
            result = self.rest_client.delete_automation(delete_id)
            return result

        except Exception as e:
            return {"success": False, "error": f"Failed to delete automation: {str(e)}"}
