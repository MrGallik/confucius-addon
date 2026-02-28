"""
Entity tools - search, get details, and control entities.
Implements the 3 core tools for entity management.
"""

from typing import Dict, List, Optional


class EntityTools:
    """Entity search and control tools"""

    def __init__(self, rest_client):
        self.rest_client = rest_client

    def execute(self, function_name: str, arguments: dict) -> dict:
        """Route to appropriate method"""
        if function_name == "search_entities":
            return self.search_entities(**arguments)
        elif function_name == "get_entity_details":
            return self.get_entity_details(**arguments)
        elif function_name == "control_entity":
            return self.control_entity(**arguments)
        else:
            return {
                "success": False,
                "error": f"Unknown function: {function_name}"
            }

    def search_entities(self, query: str = "", domains: List[str] = None,
                       limit: int = 50) -> dict:
        """Search for entities with area support"""
        try:
            # Get all entity states
            all_entities = self.rest_client.get_states()

            # Get entity registry for area information
            try:
                import logging
                logger = logging.getLogger(__name__)

                logger.info("Fetching entity registry...")
                entity_registry = self.rest_client.get_entities()
                logger.info(f"Got {len(entity_registry)} entities from registry")

                entity_area_map = {
                    e['entity_id']: e.get('area_id')
                    for e in entity_registry
                }

                # Get areas for name lookup
                logger.info("Fetching areas...")
                areas = self.rest_client.get_areas()
                logger.info(f"Got {len(areas)} areas: {[a.get('name', a.get('area_id')) for a in areas]}")

                area_name_map = {
                    a['area_id']: a['name']
                    for a in areas
                }
            except Exception as e:
                # If registry is not accessible, continue without area info
                import logging
                import traceback
                logger = logging.getLogger(__name__)
                logger.error(f"⚠️  Could not fetch area info: {e}")
                logger.error(f"Exception type: {type(e).__name__}")
                logger.error(f"Traceback: {traceback.format_exc()}")
                entity_area_map = {}
                area_name_map = {}

            # Filter by domain if specified
            if domains:
                all_entities = [
                    e for e in all_entities
                    if e['entity_id'].split('.')[0] in domains
                ]

            # If query is provided, filter by search terms
            if query:
                query_lower = query.lower()
                filtered = []

                for entity in all_entities:
                    entity_id = entity['entity_id'].lower()
                    friendly_name = entity.get('attributes', {}).get('friendly_name', '').lower()

                    # Get area name for this entity
                    area_id = entity_area_map.get(entity['entity_id'])
                    area_name = area_name_map.get(area_id, '').lower() if area_id else ''

                    # Search in entity_id, friendly_name, OR area_name
                    if (query_lower in entity_id or
                        query_lower in friendly_name or
                        query_lower in area_name):
                        filtered.append(entity)

                all_entities = filtered

            # If no query provided and domains specified, return all in that domain
            # This solves the "Light in Dorm room" problem

            # Apply limit
            limited = all_entities[:limit]

            # Return enriched entity info with area
            results = []
            for entity in limited:
                area_id = entity_area_map.get(entity['entity_id'])
                area_name = area_name_map.get(area_id) if area_id else None

                result = {
                    "entity_id": entity['entity_id'],
                    "name": entity.get('attributes', {}).get('friendly_name', entity['entity_id']),
                    "state": entity['state'],
                    "domain": entity['entity_id'].split('.')[0]
                }

                if area_name:
                    result["area"] = area_name

                results.append(result)

            return {
                "success": True,
                "entities": results,
                "total_found": len(results),
                "total_available": len(all_entities),
                "search_info": f"Searched {len(all_entities)} entities" + (f" in domains {domains}" if domains else "") + (f" for '{query}'" if query else "")
            }

        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to search entities: {str(e)}"
            }

    def get_entity_details(self, entity_id: str) -> dict:
        """Get details for a specific entity"""
        try:
            entity_data = self.rest_client.get_states(entity_id)[0]

            return {
                "success": True,
                "entity": {
                    "entity_id": entity_data['entity_id'],
                    "name": entity_data.get('attributes', {}).get('friendly_name', entity_id),
                    "state": entity_data['state'],
                    "domain": entity_id.split('.')[0],
                    "attributes": entity_data.get('attributes', {}),
                    "last_changed": entity_data.get('last_changed'),
                    "last_updated": entity_data.get('last_updated')
                }
            }

        except Exception as e:
            return {
                "success": False,
                "error": f"Entity not found or error: {str(e)}"
            }

    def control_entity(self, entity_id: str, service: str,
                      service_data: Optional[Dict] = None) -> dict:
        """Control an entity"""
        try:
            # Parse service into domain and service name
            if '.' in service:
                domain, service_name = service.split('.', 1)
            else:
                # Assume domain from entity_id
                domain = entity_id.split('.')[0]
                service_name = service

            # Call the service
            self.rest_client.call_service(
                domain=domain,
                service=service_name,
                entity_id=entity_id,
                service_data=service_data or {}
            )

            # Get new state
            new_state_data = self.rest_client.get_states(entity_id)[0]

            return {
                "success": True,
                "message": f"Successfully called {service} on {entity_id}",
                "new_state": new_state_data['state'],
                "entity_id": entity_id
            }

        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to control entity: {str(e)}"
            }
