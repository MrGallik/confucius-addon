"""
Home Assistant entity state and service calls via REST API.
"""

import requests
from typing import Optional, Dict, List


class EntityClient:
    """REST API client for entity states and service calls."""

    def __init__(self, base_url: str, headers: dict):
        self.base_url = base_url
        self.headers = headers

    def get_states(self, entity_id: Optional[str] = None) -> List[Dict]:
        """
        Get entity states.
        If entity_id provided, returns single entity.
        Otherwise returns all entities.
        """
        if entity_id:
            url = f"{self.base_url}/states/{entity_id}"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return [response.json()]
        else:
            url = f"{self.base_url}/states"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()

    def call_service(self, domain: str, service: str,
                     entity_id: Optional[str] = None,
                     service_data: Optional[Dict] = None) -> Dict:
        """
        Call a Home Assistant service.

        Args:
            domain: Service domain (e.g., 'light')
            service: Service name (e.g., 'turn_on')
            entity_id: Target entity (optional)
            service_data: Additional parameters (optional)
        """
        url = f"{self.base_url}/services/{domain}/{service}"

        payload = service_data or {}
        if entity_id:
            payload['entity_id'] = entity_id

        response = requests.post(url, json=payload, headers=self.headers)
        response.raise_for_status()
        return response.json()
