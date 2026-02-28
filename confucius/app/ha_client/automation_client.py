"""
Home Assistant automation management via REST API.
"""

import logging
import requests
from typing import Dict

from .yaml_manager import YAMLManager

logger = logging.getLogger(__name__)


class AutomationClient:
    """REST API client for automation CRUD and related services."""

    def __init__(self, base_url: str, headers: dict):
        self.base_url = base_url
        self.headers = headers

    def get_services(self) -> Dict:
        """
        Get all available services organized by domain.

        Returns:
            dict: Services organized by domain {domain: {service_name: service_info}}
        """
        url = f"{self.base_url}/services"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()

        services_list = response.json()
        services_dict = {}
        for domain_services in services_list:
            domain = domain_services.get('domain')
            services = domain_services.get('services', {})
            services_dict[domain] = services
        return services_dict

    def render_template(self, template: str) -> str:
        """
        Render a Jinja2 template using Home Assistant.

        Args:
            template: Jinja2 template string to render

        Returns:
            str: Rendered template result
        """
        url = f"{self.base_url}/template"
        response = requests.post(
            url,
            json={"template": template},
            headers=self.headers
        )
        response.raise_for_status()
        return response.text

    def get_automation_config(self, automation_id: str) -> Dict:
        """
        Get automation configuration by ID.

        Args:
            automation_id: The automation ID (without 'automation.' prefix)

        Returns:
            dict: Full automation configuration
        """
        url = f"{self.base_url}/config/automation/config/{automation_id}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()

    def create_automation(self, automation_id: str, config: Dict) -> Dict:
        """
        Create (or overwrite) an automation config via REST API and reload automations.

        Args:
            automation_id: The automation ID (slug)
            config: The full automation configuration (alias, trigger, action, etc.)

        Returns:
            dict: Result (usually just the config or simple success status)
        """
        url = f"{self.base_url}/config/automation/config/{automation_id}"
        response = requests.post(url, json=config, headers=self.headers)
        response.raise_for_status()
        result = response.json()

        # Reload automations so the new automation becomes active immediately
        try:
            requests.post(
                f"{self.base_url}/services/automation/reload",
                headers=self.headers,
            ).raise_for_status()
        except Exception as e:
            logger.warning("Automation saved but reload failed: %s", e)

        return result

    def update_automation(self, automation_id: str, config: Dict) -> Dict:
        """
        Update an automation config via REST API.
        Actually uses the same endpoint as create (POST), replacing the config.
        """
        return self.create_automation(automation_id, config)

    def delete_automation(self, automation_id: str) -> Dict:
        """
        Delete an automation via direct YAML file manipulation.

        Note: Home Assistant REST API does not support DELETE for automations
        (returns 405 Method Not Allowed). This method manipulates automations.yaml
        directly and then reloads automations.

        Args:
            automation_id: Automation ID (numerical id, slug, or entity_id)

        Returns:
            Result dictionary with success status
        """
        yaml_manager = YAMLManager()
        result = yaml_manager.delete_automation(automation_id)

        if result.get("success"):
            try:
                url = f"{self.base_url}/services/automation/reload"
                requests.post(url, headers=self.headers).raise_for_status()
                result["message"] += " and automations reloaded"
            except Exception as e:
                result["warning"] = f"Automation deleted but reload failed: {str(e)}. Please reload manually."

        return result
