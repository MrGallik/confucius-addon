"""
Tool executor - orchestrates tool execution.
Routes tool calls to appropriate handlers.
"""

from typing import Dict
from .entity_tools import EntityTools
from .helper_tools import HelperTools
from .automation_tools import AutomationTools
from .dashboard_tools import DashboardTools


class ToolExecutor:
    """Tool executor for entity control, helper management, automations, and dashboards"""

    # Helper tool names for routing (storage-backed and template helpers unified)
    HELPER_TOOL_NAMES = [
        'create_helper',
        'list_helpers',
        'get_helper_details',
        'update_helper',
        'delete_helper',
        'control_helper',
    ]

    # Automation tool names for routing
    AUTOMATION_TOOL_NAMES = [
        'list_services',
        'render_template',
        'list_automations',
        'get_automation_details',
        'create_automation',
        'update_automation',
        'delete_automation',
    ]

    # Dashboard tool names for routing
    DASHBOARD_TOOL_NAMES = [
        'list_dashboards',
        'get_dashboard_config',
        'create_dashboard',
        'update_dashboard',
        'delete_dashboard',
        'create_view',
        'update_view',
        'delete_view',
        'create_card',
        'update_card',
        'delete_card',
    ]

    def __init__(self, rest_client, helper_service, automation_service=None, dashboard_service=None):
        self.entity_tools = EntityTools(rest_client)
        self.helper_tools = HelperTools(helper_service)
        self.automation_tools = AutomationTools(automation_service) if automation_service else None
        self.dashboard_tools = DashboardTools(dashboard_service) if dashboard_service else None

    def execute(self, function_name: str, arguments: dict) -> dict:
        """Execute a tool and return result"""
        try:
            # Route to appropriate tool handler
            if function_name in self.HELPER_TOOL_NAMES:
                return self.helper_tools.execute(function_name, arguments)
            elif function_name in self.AUTOMATION_TOOL_NAMES:
                if self.automation_tools:
                    return self.automation_tools.execute(function_name, arguments)
                else:
                    return {
                        "success": False,
                        "error": "Automation service not configured"
                    }
            elif function_name in self.DASHBOARD_TOOL_NAMES:
                if self.dashboard_tools:
                    return self.dashboard_tools.execute(function_name, arguments)
                else:
                    return {
                        "success": False,
                        "error": "Dashboard service not configured"
                    }
            else:
                return self.entity_tools.execute(function_name, arguments)
        except Exception as e:
            return {
                "success": False,
                "error": f"Tool execution error: {str(e)}"
            }
