export function getToolStartMessage(toolName, args) {
  switch (toolName) {
    case 'search_entities': return `Searching for entities: "${args?.query || ''}"`
    case 'get_entity_details': return `Getting details for: ${args?.entity_id || ''}`
    case 'control_entity': return `Controlling entity: ${args?.entity_id || ''}`
    case 'create_helper': return `Creating ${args?.helper_type || 'helper'}: "${args?.name || ''}"`
    case 'list_helpers': return `Listing helpers${args?.helper_type ? ': ' + args.helper_type : ''}`
    case 'update_helper': return `Updating helper: ${args?.entity_id || ''}`
    case 'delete_helper': return `Deleting helper: ${args?.entity_id || ''}`
    case 'control_helper': return `Controlling helper: ${args?.entity_id || ''}`
    default: return `Executing: ${toolName}`
  }
}

export function getToolCompleteMessage(toolName, result) {
  if (!result?.success) return result?.error || 'Operation failed'
  switch (toolName) {
    case 'search_entities': return `Found ${result.count ?? 0} entities`
    case 'get_entity_details': return `Got details for ${result.entity_id || 'entity'}`
    case 'control_entity': return `Controlled ${result.entity_id || 'entity'}: ${result.state || ''}`
    case 'create_helper': return `Created helper: ${result.entity_id || ''}`
    case 'list_helpers': return `Listed ${result.count ?? 0} helpers`
    case 'update_helper': return `Updated helper: ${result.entity_id || ''}`
    case 'delete_helper': return `Deleted helper: ${result.entity_id || ''}`
    case 'control_helper': return `Controlled helper: ${result.entity_id || ''}`
    default: return 'Done'
  }
}
