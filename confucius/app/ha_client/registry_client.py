"""
Home Assistant registry queries via WebSocket API.
Covers area, device, and entity registries.
"""

import json
from typing import Dict, List

from .ws_helper import ws_connect


class RegistryClient:
    """WebSocket client for Home Assistant registry queries."""

    def __init__(self, base_url: str, token: str):
        self.base_url = base_url
        self.token = token

    def get_areas(self) -> List[Dict]:
        """Get all areas configured in Home Assistant."""
        ws = ws_connect(self.base_url, self.token)
        try:
            ws.send(json.dumps({"id": 1, "type": "config/area_registry/list"}))
            result = json.loads(ws.recv())
            return result.get("result", [])
        finally:
            ws.close()

    def get_devices(self) -> List[Dict]:
        """Get all devices configured in Home Assistant."""
        ws = ws_connect(self.base_url, self.token)
        try:
            ws.send(json.dumps({"id": 1, "type": "config/device_registry/list"}))
            result = json.loads(ws.recv())
            return result.get("result", [])
        finally:
            ws.close()

    def get_entities(self) -> List[Dict]:
        """Get entity registry (includes area assignments)."""
        ws = ws_connect(self.base_url, self.token)
        try:
            ws.send(json.dumps({"id": 1, "type": "config/entity_registry/list"}))
            result = json.loads(ws.recv())
            return result.get("result", [])
        finally:
            ws.close()
