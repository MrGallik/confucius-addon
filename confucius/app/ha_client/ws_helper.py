"""
Shared WebSocket helper for Home Assistant WebSocket API.
Handles the repeated auth handshake so sub-clients don't duplicate it.
"""

import websocket
import json


def ws_url_from_base(base_url: str) -> str:
    """Convert HTTP base URL to WebSocket URL."""
    return (base_url
            .replace('http://', 'ws://')
            .replace('https://', 'wss://')
            .replace('/api', '/api/websocket'))


def ws_connect(base_url: str, token: str):
    """
    Open a WebSocket connection to Home Assistant and complete authentication.

    Args:
        base_url: HTTP base URL (e.g. http://supervisor/core/api)
        token: Bearer token for authentication

    Returns:
        Authenticated websocket.WebSocket object (caller must close it)

    Raises:
        Exception: if connection or auth fails
    """
    ws = websocket.create_connection(ws_url_from_base(base_url), timeout=10)

    auth_required = json.loads(ws.recv())
    if auth_required.get("type") != "auth_required":
        ws.close()
        raise Exception(f"Unexpected WebSocket message: {auth_required.get('type')}")

    ws.send(json.dumps({"type": "auth", "access_token": token}))

    auth_result = json.loads(ws.recv())
    if auth_result.get("type") != "auth_ok":
        ws.close()
        raise Exception(f"WebSocket auth failed: {auth_result.get('message', 'Unknown error')}")

    return ws
