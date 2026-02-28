"""Configuration and service initialization for Confucius."""
import os
import logging

from ai.openai_provider import OpenAIProvider
from services.history.history_service import HistoryService
from services.helpers.helper_service import HelperService
from services.automation.automation_service import AutomationService
from services.dashboard.dashboard_service import DashboardService
from ha_client.rest_client import RESTClient
from tools.tool_executor import ToolExecutor

# Environment variables
SUPERVISOR_TOKEN = os.environ.get("SUPERVISOR_TOKEN")
HA_API_BASE = os.environ.get("HA_API_BASE", "http://supervisor/core/api")
AI_PROVIDER = os.environ.get("AI_PROVIDER", "chatgpt").lower()
AI_MODEL = os.environ.get("AI_MODEL", "gpt-4o-mini")
API_KEY = os.environ.get("API_KEY")

# Global service instances
ai_provider = None
provider_name = None
history_service = None
rest_client = None
helper_service = None
automation_service = None
dashboard_service = None
tool_executor = None

# Configure logging
def setup_logging():
    """Configure logging for the application."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Silence noisy third-party loggers
    logging.getLogger('httpcore').setLevel(logging.WARNING)
    logging.getLogger('httpx').setLevel(logging.WARNING)
    logging.getLogger('openai').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('werkzeug').setLevel(logging.WARNING)
    logging.getLogger('gevent').setLevel(logging.WARNING)
    logging.getLogger('gevent.pywsgi').setLevel(logging.WARNING)

def init_ai_provider():
    """Initialize AI provider based on environment configuration."""
    global ai_provider, provider_name

    if AI_PROVIDER == "chatgpt":
        base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")

        if API_KEY:
            try:
                ai_provider = OpenAIProvider(
                    api_key=API_KEY,
                    base_url=base_url,
                    model=AI_MODEL
                )
                provider_name = f"ChatGPT ({AI_MODEL})"
                print(f"AI Provider initialized: {provider_name}")
            except Exception as e:
                print(f"Failed to initialize ChatGPT provider: {e}")
        else:
            print("ChatGPT selected but no API key provided")

    elif AI_PROVIDER == "claude":
        # Phase 4: Implement Claude provider
        print("Claude provider not yet implemented (Phase 4)")

    elif AI_PROVIDER == "gemini":
        # Phase 4: Implement Gemini provider
        print("Gemini provider not yet implemented (Phase 4)")

    else:
        print(f"Unknown AI provider: {AI_PROVIDER}. Defaulting to ChatGPT.")

def init_history_service():
    """Initialize conversation history service."""
    global history_service
    history_service = HistoryService(data_dir="/data/conversations")
    print("History service initialized")

def init_ha_client():
    """Initialize Home Assistant REST client, services, and tool executor."""
    global rest_client, helper_service, automation_service, dashboard_service, tool_executor

    if SUPERVISOR_TOKEN:
        rest_client = RESTClient(base_url=HA_API_BASE, token=SUPERVISOR_TOKEN)
        helper_service = HelperService(rest_client)
        automation_service = AutomationService(rest_client)
        dashboard_service = DashboardService(rest_client)
        tool_executor = ToolExecutor(rest_client, helper_service, automation_service, dashboard_service)
        print("Home Assistant REST client initialized")
        print("Helper service initialized")
        print("Automation service initialized")
        print("Dashboard service initialized")
    else:
        rest_client = None
        helper_service = None
        automation_service = None
        dashboard_service = None
        tool_executor = None
        print("WARNING: No SUPERVISOR_TOKEN - HA integration disabled")

def init_all():
    """Initialize all services."""
    setup_logging()
    init_ai_provider()
    init_history_service()
    init_ha_client()

def get_ai_provider():
    """Get the initialized AI provider."""
    return ai_provider

def get_provider_name():
    """Get the AI provider name."""
    return provider_name

def get_history_service():
    """Get the initialized history service."""
    return history_service

def get_rest_client():
    """Get the initialized REST client."""
    return rest_client

def get_helper_service():
    """Get the initialized helper service."""
    return helper_service

def get_automation_service():
    """Get the initialized automation service."""
    return automation_service

def get_dashboard_service():
    """Get the initialized dashboard service."""
    return dashboard_service

def get_tool_executor():
    """Get the initialized tool executor."""
    return tool_executor

def is_ha_connected():
    """Check if Home Assistant is connected."""
    return SUPERVISOR_TOKEN is not None

def is_ai_connected():
    """Check if AI provider is connected."""
    return ai_provider is not None
