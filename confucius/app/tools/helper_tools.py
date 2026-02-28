"""
Helper tools - create, list, update, delete, and control helper entities.
Implements the 6 core tools for helper management.
"""

from typing import Dict, Optional, Any


class HelperTools:
    """Helper creation and management tools"""

    def __init__(self, helper_service):
        self.helper_service = helper_service

    def execute(self, function_name: str, arguments: dict) -> dict:
        """Route to appropriate method"""
        if function_name == "create_helper":
            return self.create_helper(**arguments)
        elif function_name == "list_helpers":
            return self.list_helpers(**arguments)
        elif function_name == "get_helper_details":
            return self.get_helper_details(**arguments)
        elif function_name == "update_helper":
            return self.update_helper(**arguments)
        elif function_name == "delete_helper":
            return self.delete_helper(**arguments)
        elif function_name == "control_helper":
            return self.control_helper(**arguments)
        else:
            return {
                "success": False,
                "error": f"Unknown function: {function_name}"
            }

    def create_helper(self, helper_type: str, name: str, **kwargs) -> dict:
        """
        Create a new helper entity.

        Args:
            helper_type: Type of helper (input_button, input_boolean, etc.)
            name: Friendly name for the helper
            **kwargs: Type-specific configuration (min, max, options, icon, etc.)

        Returns:
            dict: Success/error response with entity_id
        """
        import json

        # Convert JSON string parameters to dicts (AI sometimes serializes objects as strings)
        json_fields = ['turn_on', 'turn_off', 'time_window']
        for field in json_fields:
            if field in kwargs and isinstance(kwargs[field], str):
                try:
                    kwargs[field] = json.loads(kwargs[field])
                except json.JSONDecodeError:
                    pass  # Keep as string if not valid JSON

        return self.helper_service.create_helper(helper_type, name, **kwargs)

    def list_helpers(self, helper_type: Optional[str] = None, query: str = "") -> dict:
        """
        List existing helper entities.

        Args:
            helper_type: Optional filter by specific type
            query: Optional search query for helper names

        Returns:
            dict: Success response with list of helpers
        """
        return self.helper_service.list_helpers(helper_type, query)

    def get_helper_details(self, entity_id: str) -> dict:
        """
        Get detailed information about a specific helper.

        Args:
            entity_id: Full entity ID (e.g., 'input_boolean.vacation_mode')

        Returns:
            dict: Success response with helper details
        """
        return self.helper_service.get_helper_details(entity_id)

    def update_helper(self, entity_id: str, **kwargs) -> dict:
        """
        Update an existing helper's configuration.

        Args:
            entity_id: Full entity ID
            **kwargs: Fields to update (name, icon, min, max, options, etc.)

        Returns:
            dict: Success/error response
        """
        return self.helper_service.update_helper(entity_id, **kwargs)

    def delete_helper(self, entity_id: str) -> dict:
        """
        Delete a helper entity.

        Args:
            entity_id: Full entity ID

        Returns:
            dict: Success/error response
        """
        return self.helper_service.delete_helper(entity_id)

    def control_helper(self, entity_id: str, action: str, value: Any = None) -> dict:
        """
        Control a helper entity (set value, toggle, etc.).

        Args:
            entity_id: Full entity ID
            action: Action to perform (turn_on, set_value, select_option, etc.)
            value: Optional value for actions that require it

        Returns:
            dict: Success response with new state
        """
        return self.helper_service.control_helper(entity_id, action, value)
