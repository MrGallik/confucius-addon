"""
Home Assistant API client facade.
Composes all sub-clients into a single RESTClient used throughout the application.
"""

from typing import Optional, Dict, List

from .entity_client import EntityClient
from .registry_client import RegistryClient
from .helper_client import HelperClient
from .automation_client import AutomationClient
from .dashboard_client import DashboardClient
from .config_flow_client import ConfigFlowClient


class RESTClient:
    """
    Facade that composes all Home Assistant API sub-clients.
    Provides the same public interface as before so callers need no changes.
    """

    def __init__(self, base_url: str, token: str):
        self.base_url = base_url.rstrip('/')
        self.token = token
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        self._entity = EntityClient(self.base_url, self.headers)
        self._registry = RegistryClient(self.base_url, token)
        self._helper = HelperClient(self.base_url, token)
        self._automation = AutomationClient(self.base_url, self.headers)
        self._dashboard = DashboardClient(self.base_url, token)
        self._config_flow = ConfigFlowClient(self.base_url, self.headers, token)

    # ==================== Entity (REST) ====================

    def get_states(self, entity_id: Optional[str] = None) -> List[Dict]:
        return self._entity.get_states(entity_id)

    def call_service(self, domain: str, service: str,
                     entity_id: Optional[str] = None,
                     service_data: Optional[Dict] = None) -> Dict:
        return self._entity.call_service(domain, service, entity_id, service_data)

    # ==================== Registry (WebSocket) ====================

    def get_areas(self) -> List[Dict]:
        return self._registry.get_areas()

    def get_devices(self) -> List[Dict]:
        return self._registry.get_devices()

    def get_entities(self) -> List[Dict]:
        return self._registry.get_entities()

    # ==================== Helpers (WebSocket) ====================

    def create_helper_ws(self, helper_type: str, name: str, config: Dict) -> Dict:
        return self._helper.create_helper_ws(helper_type, name, config)

    def update_helper_ws(self, entity_id: str, updates: Dict) -> Dict:
        return self._helper.update_helper_ws(entity_id, updates)

    def delete_helper_ws(self, entity_id: str) -> Dict:
        return self._helper.delete_helper_ws(entity_id)

    def list_helpers_ws(self, helper_type: Optional[str] = None) -> Dict:
        return self._helper.list_helpers_ws(helper_type)

    # ==================== Automations (REST) ====================

    def get_services(self) -> Dict:
        return self._automation.get_services()

    def render_template(self, template: str) -> str:
        return self._automation.render_template(template)

    def get_automation_config(self, automation_id: str) -> Dict:
        return self._automation.get_automation_config(automation_id)

    def create_automation(self, automation_id: str, config: Dict) -> Dict:
        return self._automation.create_automation(automation_id, config)

    def update_automation(self, automation_id: str, config: Dict) -> Dict:
        return self._automation.update_automation(automation_id, config)

    def delete_automation(self, automation_id: str) -> Dict:
        return self._automation.delete_automation(automation_id)

    # ==================== Dashboards (WebSocket) ====================

    def list_dashboards_ws(self) -> Dict:
        return self._dashboard.list_dashboards_ws()

    def get_dashboard_config_ws(self, url_path: Optional[str] = None) -> Dict:
        return self._dashboard.get_dashboard_config_ws(url_path)

    def save_dashboard_config_ws(self, config: Dict, url_path: Optional[str] = None) -> Dict:
        return self._dashboard.save_dashboard_config_ws(config, url_path)

    def create_dashboard_ws(self, url_path: str, title: str,
                            icon: Optional[str] = None,
                            require_admin: bool = False,
                            show_in_sidebar: bool = True) -> Dict:
        return self._dashboard.create_dashboard_ws(url_path, title, icon, require_admin, show_in_sidebar)

    def update_dashboard_ws(self, dashboard_id: str, **updates) -> Dict:
        return self._dashboard.update_dashboard_ws(dashboard_id, **updates)

    def delete_dashboard_ws(self, dashboard_id: str) -> Dict:
        return self._dashboard.delete_dashboard_ws(dashboard_id)

    # ==================== Config Entry Flows (REST) ====================

    def start_config_flow(self, handler: str, show_advanced: bool = False) -> Dict:
        return self._config_flow.start_config_flow(handler, show_advanced)

    def get_config_flow(self, flow_id: str) -> Dict:
        return self._config_flow.get_config_flow(flow_id)

    def submit_config_flow_step(self, flow_id: str, user_input: Dict) -> Dict:
        return self._config_flow.submit_config_flow_step(flow_id, user_input)

    def abort_config_flow(self, flow_id: str) -> Dict:
        return self._config_flow.abort_config_flow(flow_id)

    def delete_config_entry(self, entry_id: str) -> Dict:
        return self._config_flow.delete_config_entry(entry_id)

    def reload_config_entry(self, entry_id: str) -> Dict:
        return self._config_flow.reload_config_entry(entry_id)

    def start_options_flow(self, entry_id: str) -> Dict:
        return self._config_flow.start_options_flow(entry_id)

    def submit_options_flow_step(self, flow_id: str, user_input: Dict) -> Dict:
        return self._config_flow.submit_options_flow_step(flow_id, user_input)

    def abort_options_flow(self, flow_id: str) -> Dict:
        return self._config_flow.abort_options_flow(flow_id)

    # ==================== Config Entry Queries (WebSocket) ====================

    def get_config_entries_ws(self, domain: Optional[str] = None) -> Dict:
        return self._config_flow.get_config_entries_ws(domain)

    def get_config_entry_ws(self, entry_id: str) -> Dict:
        return self._config_flow.get_config_entry_ws(entry_id)
