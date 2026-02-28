"""User-friendly display messages for tool calls."""

def get_tool_start_message(tool_name: str, arguments: dict) -> str:
    """Generate user-friendly start message for a tool call."""

    messages = {
        # Entity tools
        'search_entities': lambda a: f"Searching for {a.get('query', 'entities')}...",
        'get_entity_details': lambda a: f"Getting details for {a.get('entity_id', 'entity')}...",
        'control_entity': lambda a: f"Controlling {a.get('entity_id', 'entity')}...",
        # Helper tools
        'create_helper': lambda a: f"Creating {a.get('helper_type', 'helper')} '{a.get('name', '')}'...",
        'list_helpers': lambda a: f"Listing {a.get('helper_type', 'all')} helpers...",
        'get_helper_details': lambda a: f"Getting details for {a.get('entity_id', 'helper')}...",
        'update_helper': lambda a: f"Updating helper {a.get('entity_id', '')}...",
        'delete_helper': lambda a: f"Deleting helper {a.get('entity_id', '')}...",
        'control_helper': lambda a: f"Controlling helper {a.get('entity_id', '')}...",
        # Automation tools
        'list_services': lambda a: f"Listing services for {a.get('domain', 'all domains')}...",
        'render_template': lambda a: "Rendering template...",
        'list_automations': lambda a: f"Listing automations{' matching ' + repr(a.get('query')) if a.get('query') else ''}...",
        'get_automation_details': lambda a: f"Getting details for automation {a.get('automation_id', '')}...",
        'create_automation': lambda a: f"Creating automation '{a.get('alias', 'new_automation')}'...",
        'update_automation': lambda a: f"Updating automation {a.get('automation_id', '')}...",
        'delete_automation': lambda a: f"Deleting automation {a.get('automation_id', '')}...",
        # Dashboard tools
        'list_dashboards': lambda a: "Listing dashboards...",
        'get_dashboard_config': lambda a: f"Getting config for {'default' if not a.get('url_path') else a.get('url_path')} dashboard...",
        'create_dashboard': lambda a: f"Creating dashboard '{a.get('title', '')}'...",
        'update_dashboard': lambda a: f"Updating dashboard {a.get('dashboard_id', '')}...",
        'delete_dashboard': lambda a: f"Deleting dashboard {a.get('dashboard_id', '')}...",
        'create_view': lambda a: f"Creating view '{a.get('title', '')}'...",
        'update_view': lambda a: f"Updating view at index {a.get('view_index', '')}...",
        'delete_view': lambda a: f"Deleting view at index {a.get('view_index', '')}...",
        'create_card': lambda a: f"Creating {a.get('card_config', {}).get('type', 'card')} card...",
        'update_card': lambda a: f"Updating card at view {a.get('view_index')}, index {a.get('card_index')}...",
        'delete_card': lambda a: f"Deleting card at view {a.get('view_index')}, index {a.get('card_index')}...",
    }

    message_fn = messages.get(tool_name)
    if message_fn:
        return message_fn(arguments)
    return f"Executing {tool_name}..."


def get_tool_complete_message(tool_name: str, result: dict) -> str:
    """Generate user-friendly completion message for a tool result."""

    if not result.get('success'):
        return f"Error: {result.get('error', 'Tool execution failed')}"

    # Entity tool results
    if tool_name == 'search_entities':
        entities = result.get('entities', [])
        count = len(entities)
        if count == 0:
            return "No entities found"
        elif count == 1:
            return f"Found: {entities[0].get('name', entities[0].get('entity_id'))}"
        else:
            return f"Found {count} entities"

    elif tool_name == 'get_entity_details':
        entity = result.get('entity', {})
        return f"Details retrieved for {entity.get('name', entity.get('entity_id', 'entity'))}"

    elif tool_name == 'control_entity':
        new_state = result.get('new_state')
        if new_state:
            return f"Entity controlled → {new_state}"
        return "Entity controlled successfully"

    # Helper tool results
    elif tool_name == 'create_helper':
        entity_id = result.get('entity_id', '')
        return f"Helper created: {entity_id}"

    elif tool_name == 'list_helpers':
        helpers = result.get('helpers', [])
        return f"Found {len(helpers)} helpers"

    elif tool_name == 'update_helper':
        return "Helper updated successfully"

    elif tool_name == 'delete_helper':
        return "Helper deleted successfully"

    elif tool_name == 'control_helper':
        return "Helper controlled successfully"

    # Automation tool results
    elif tool_name == 'list_services':
        if result.get('domain'):
            return f"Found {result.get('total_services', 0)} services for {result.get('domain')}"
        return f"Found {result.get('total_domains', 0)} service domains"

    elif tool_name == 'render_template':
        rendered = result.get('result', '')
        if len(rendered) > 50:
            return f"Template result: {rendered[:50]}..."
        return f"Template result: {rendered}"

    elif tool_name == 'list_automations':
        automations = result.get('automations', [])
        return f"Found {len(automations)} automations"

    elif tool_name == 'get_automation_details':
        automation_id = result.get('automation_id', '')
        config = result.get('config', {})
        alias = config.get('alias', automation_id)
        return f"Retrieved config for '{alias}'"

    elif tool_name == 'create_automation':
        return f"Automation created: {result.get('entity_id', 'success')}"

    elif tool_name == 'update_automation':
        return "Automation updated successfully"

    elif tool_name == 'delete_automation':
        return "Automation deleted successfully"

    # Dashboard tool results
    elif tool_name == 'list_dashboards':
        dashboards = result.get('dashboards', [])
        return f"Found {len(dashboards)} dashboards"

    elif tool_name == 'get_dashboard_config':
        summary = result.get('summary', {})
        views_count = summary.get('views_count', 0)
        return f"Retrieved dashboard with {views_count} views"

    elif tool_name == 'create_dashboard':
        return f"Dashboard created: {result.get('url_path', 'success')}"

    elif tool_name == 'update_dashboard':
        return "Dashboard updated successfully"

    elif tool_name == 'delete_dashboard':
        return "Dashboard deleted successfully"

    elif tool_name == 'create_view':
        return f"View created at index {result.get('view_index', '?')}"

    elif tool_name == 'update_view':
        return "View updated successfully"

    elif tool_name == 'delete_view':
        return "View deleted successfully"

    elif tool_name == 'create_card':
        return f"Card created at index {result.get('card_index', '?')}"

    elif tool_name == 'update_card':
        return "Card updated successfully"

    elif tool_name == 'delete_card':
        return "Card deleted successfully"

    # Default
    return result.get('message', 'Completed successfully')
