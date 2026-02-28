/**
 * User-friendly display messages for tool calls (JavaScript version)
 * Mirrors the Python tool_display_messages.py for frontend use
 */

function getToolStartMessage(toolName, arguments) {
  const messages = {
    'search_entities': (a) => `Searching for ${a.query || 'entities'}...`,
    'get_entity_details': (a) => `Getting details for ${a.entity_id || 'entity'}...`,
    'control_entity': (a) => `Controlling ${a.entity_id || 'entity'}...`,
    'create_helper': (a) => `Creating ${a.helper_type || 'helper'} '${a.name || ''}'...`,
    'list_helpers': (a) => `Listing ${a.helper_type || 'all'} helpers...`,
    'get_helper_details': (a) => `Getting details for ${a.entity_id || 'helper'}...`,
    'update_helper': (a) => `Updating helper ${a.entity_id || ''}...`,
    'delete_helper': (a) => `Deleting helper ${a.entity_id || ''}...`,
    'control_helper': (a) => `Controlling helper ${a.entity_id || ''}...`,
  };

  const messageFn = messages[toolName];
  if (messageFn) {
    return messageFn(arguments);
  }
  return `Executing ${toolName}...`;
}

function getToolCompleteMessage(toolName, result) {
  if (!result.success) {
    return `Error: ${result.error || 'Tool execution failed'}`;
  }

  // Entity tool results
  if (toolName === 'search_entities') {
    const entities = result.entities || [];
    const count = entities.length;
    if (count === 0) {
      return "No entities found";
    } else if (count === 1) {
      return `Found: ${entities[0].name || entities[0].entity_id}`;
    } else {
      return `Found ${count} entities`;
    }
  }

  else if (toolName === 'get_entity_details') {
    const entity = result.entity || {};
    return `Details retrieved for ${entity.name || entity.entity_id || 'entity'}`;
  }

  else if (toolName === 'control_entity') {
    const newState = result.new_state;
    if (newState) {
      return `Entity controlled → ${newState}`;
    }
    return "Entity controlled successfully";
  }

  // Helper tool results
  else if (toolName === 'create_helper') {
    const entityId = result.entity_id || '';
    return `Helper created: ${entityId}`;
  }

  else if (toolName === 'list_helpers') {
    const helpers = result.helpers || [];
    return `Found ${helpers.length} helpers`;
  }

  else if (toolName === 'update_helper') {
    return "Helper updated successfully";
  }

  else if (toolName === 'delete_helper') {
    return "Helper deleted successfully";
  }

  else if (toolName === 'control_helper') {
    return "Helper controlled successfully";
  }

  // Default
  return result.message || 'Completed successfully';
}
