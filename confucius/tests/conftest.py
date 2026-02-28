"""
Shared fixtures for integration tests.

Requires environment variables:
  SUPERVISOR_TOKEN   — Home Assistant long-lived access token (required)
  HA_API_BASE        — Base URL for the HA REST API (default: http://supervisor/core/api)

Run from the project root:
  export SUPERVISOR_TOKEN=<token>
  export HA_API_BASE=http://<ha-host>:8123/api
  pytest tests/test_helpers_integration.py -v
"""

import os
import pytest

from app.ha_client.rest_client import RESTClient
from app.services.helpers.helper_service import HelperService


@pytest.fixture(scope="session")
def rest_client():
    token = os.environ["SUPERVISOR_TOKEN"]
    base_url = os.environ.get("HA_API_BASE", "http://supervisor/core/api")
    return RESTClient(base_url=base_url, token=token)


@pytest.fixture(scope="session")
def helper_service(rest_client):
    return HelperService(rest_client)
