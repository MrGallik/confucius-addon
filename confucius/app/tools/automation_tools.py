"""
Automation tools - discovery, template rendering, and automation management.
Implements tools for automation-related operations.
"""

from typing import Dict, List, Optional, Any


class AutomationTools:
    """Automation discovery and management tools"""

    def __init__(self, automation_service):
        self.automation_service = automation_service

    def execute(self, function_name: str, arguments: dict) -> dict:
        """Route to appropriate method based on function name."""
        method_map = {
            "list_services": self.list_services,
            "render_template": self.render_template,
            "list_automations": self.list_automations,
            "get_automation_details": self.get_automation_details,
            "create_automation": self.create_automation,
            "update_automation": self.update_automation,
            "delete_automation": self.delete_automation,
        }

        if function_name in method_map:
            try:
                return method_map[function_name](**arguments)
            except TypeError as e:
                return {
                    "success": False,
                    "error": f"Invalid arguments for {function_name}: {str(e)}"
                }
        return {"success": False, "error": f"Unknown function: {function_name}"}

    def list_services(self, domain: Optional[str] = None) -> dict:
        """
        List available services, optionally filtered by domain.

        Args:
            domain: Optional domain to filter (e.g., 'light', 'automation')

        Returns:
            dict: Service information
        """
        return self.automation_service.list_services(domain)

    def render_template(self, template: str) -> dict:
        """
        Render a Jinja2 template.

        Args:
            template: Jinja2 template string to render

        Returns:
            dict: Rendered result
        """
        return self.automation_service.render_template(template)

    def list_automations(self, query: str = "") -> dict:
        """
        List all automations with optional search filter.

        Args:
            query: Optional search query to filter by name/alias

        Returns:
            dict: List of automations
        """
        return self.automation_service.list_automations(query)

    def get_automation_details(self, automation_id: str) -> dict:
        """
        Get full automation configuration.

        Args:
            automation_id: Automation ID or full entity_id

        Returns:
            dict: Automation configuration
        """
        return self.automation_service.get_automation_details(automation_id)

    def _check_for_string_items(self, items: list, list_name: str) -> Optional[dict]:
        """
        Check if a list contains any string items (common AI mistake).
        Returns error dict if strings found, None if valid.
        """
        if not isinstance(items, list):
            return None  # Let downstream validation handle this

        string_items = [item for item in items if isinstance(item, str)]
        if string_items:
            # Show first 3 invalid items as examples
            examples = string_items[:3]
            return {
                "success": False,
                "error": (
                    f"INVALID: {list_name}[] contains {len(string_items)} string(s) instead of objects. "
                    f"Invalid items: {examples}. "
                    f"{list_name.capitalize()}[] must ONLY contain objects like "
                    f"{{'service': '...', 'target': {{...}}}} or {{'choose': [...]}}. "
                    f"Do NOT include 'mode', 'description', or other strings in {list_name}[] - "
                    f"pass them as separate parameters to create_automation()."
                )
            }
        return None

    def create_automation(self, alias: str, trigger: list, action: list, **kwargs) -> dict:
        """
        Create a new automation with pre-validation for common AI mistakes.
        """
        # Pre-validate: check for strings in trigger/action arrays
        trigger_error = self._check_for_string_items(trigger, "trigger")
        if trigger_error:
            return trigger_error

        action_error = self._check_for_string_items(action, "action")
        if action_error:
            return action_error

        return self.automation_service.create_automation(alias, trigger, action, **kwargs)

    def update_automation(self, automation_id: str, **kwargs) -> dict:
        """
        Update an existing automation with pre-validation for common AI mistakes.
        """
        # Pre-validate trigger and action if provided
        if 'trigger' in kwargs:
            trigger_error = self._check_for_string_items(kwargs['trigger'], "trigger")
            if trigger_error:
                return trigger_error

        if 'action' in kwargs:
            action_error = self._check_for_string_items(kwargs['action'], "action")
            if action_error:
                return action_error

        return self.automation_service.update_automation(automation_id, **kwargs)

    def delete_automation(self, automation_id: str) -> dict:
        """
        Delete an automation.
        """
        return self.automation_service.delete_automation(automation_id)
