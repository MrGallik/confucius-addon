"""
YAML Manager for Home Assistant configuration files.
Handles direct manipulation of automations.yaml for operations not supported by REST API.
"""

import os
import re
import logging
import tempfile
import shutil
from typing import Dict, List, Optional, Any

import yaml

logger = logging.getLogger(__name__)


class YAMLManager:
    """Manages YAML configuration files for Home Assistant."""

    def __init__(self, config_path: str = "/config"):
        """
        Initialize YAML manager.

        Args:
            config_path: Path to Home Assistant config directory
        """
        self.config_path = config_path
        self.automations_file = os.path.join(config_path, "automations.yaml")

    def _generate_slug(self, alias: str) -> str:
        """
        Generate a slug from an alias (same logic as automation_service).

        Args:
            alias: Friendly name of automation

        Returns:
            Slugified ID string
        """
        # Remove special characters, keep only alphanumeric and spaces/hyphens
        slug = re.sub(r"[^a-zA-Z0-9\s\-]", "", alias)
        # Convert to lowercase, replace spaces and hyphens with underscores
        slug = slug.lower().strip().replace(' ', '_').replace('-', '_')
        # Remove consecutive underscores
        slug = re.sub(r'_+', '_', slug)
        # Remove leading/trailing underscores
        slug = slug.strip('_')
        return slug or "automation"

    def read_automations(self) -> List[Dict[str, Any]]:
        """
        Read automations from automations.yaml.

        Returns:
            List of automation dictionaries

        Raises:
            FileNotFoundError: If automations.yaml doesn't exist
            yaml.YAMLError: If YAML parsing fails
        """
        if not os.path.exists(self.automations_file):
            raise FileNotFoundError(f"Automations file not found: {self.automations_file}")

        with open(self.automations_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Handle empty file
        if not content.strip():
            return []

        automations = yaml.safe_load(content)

        # Handle null/None result from empty YAML
        if automations is None:
            return []

        # Ensure it's a list
        if not isinstance(automations, list):
            raise ValueError(f"Expected list of automations, got {type(automations).__name__}")

        return automations

    def write_automations(self, automations: List[Dict[str, Any]]) -> None:
        """
        Write automations to automations.yaml using atomic write.

        Args:
            automations: List of automation dictionaries
        """
        # Write to temporary file first
        fd, temp_path = tempfile.mkstemp(suffix='.yaml', dir=self.config_path)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                yaml.dump(
                    automations,
                    f,
                    default_flow_style=False,
                    allow_unicode=True,
                    sort_keys=False
                )

            # Atomic rename
            shutil.move(temp_path, self.automations_file)
            logger.info(f"Successfully wrote {len(automations)} automations to {self.automations_file}")

        except Exception as e:
            # Clean up temp file on error
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise e

    def find_automation_index(
        self,
        automations: List[Dict[str, Any]],
        automation_id: str
    ) -> Optional[int]:
        """
        Find the index of an automation by ID.

        Supports matching by:
        - Numerical ID (the 'id' field in YAML)
        - Slug (derived from alias)
        - Full entity_id (automation.xxx)

        Args:
            automations: List of automation dictionaries
            automation_id: ID to search for

        Returns:
            Index of matching automation, or None if not found.
            If multiple automations match (data corruption), logs a warning and
            returns the first match.
        """
        # Normalize input: remove "automation." prefix if present
        search_id = automation_id
        if search_id.startswith("automation."):
            search_id = search_id[len("automation."):]

        matches = []
        for i, auto in enumerate(automations):
            # Check numerical ID
            auto_id = str(auto.get('id', ''))
            if auto_id == search_id:
                matches.append(i)
                continue

            # Check slug derived from alias
            alias = auto.get('alias', '')
            if alias:
                slug = self._generate_slug(alias)
                if slug == search_id:
                    matches.append(i)

        if not matches:
            return None

        if len(matches) > 1:
            logger.warning(
                "Found %d automations matching '%s' (indices %s). "
                "This may indicate duplicate IDs in automations.yaml. "
                "Using the first match.",
                len(matches), automation_id, matches,
            )

        return matches[0]

    def delete_automation(self, automation_id: str) -> Dict[str, Any]:
        """
        Delete an automation from automations.yaml.

        Args:
            automation_id: ID of automation to delete (numerical ID, slug, or entity_id)

        Returns:
            Result dictionary with success status and message
        """
        try:
            # Read current automations
            automations = self.read_automations()

            # Find the automation
            index = self.find_automation_index(automations, automation_id)

            if index is None:
                return {
                    "success": False,
                    "error": f"Automation '{automation_id}' not found in {self.automations_file}. "
                             "Use list_automations() to see available automations."
                }

            # Get info for response message
            deleted_auto = automations[index]
            deleted_alias = deleted_auto.get('alias', automation_id)
            deleted_id = deleted_auto.get('id', 'unknown')

            # Remove from list
            automations.pop(index)

            # Write back
            self.write_automations(automations)

            return {
                "success": True,
                "message": f"Automation '{deleted_alias}' (id: {deleted_id}) deleted successfully",
                "deleted_automation": {
                    "id": deleted_id,
                    "alias": deleted_alias
                }
            }

        except FileNotFoundError as e:
            return {
                "success": False,
                "error": f"Cannot delete automation: {str(e)}. "
                         "The automations.yaml file may not exist or automations are stored in HA database."
            }

        except yaml.YAMLError as e:
            return {
                "success": False,
                "error": f"Failed to parse automations.yaml: {str(e)}"
            }

        except Exception as e:
            logger.exception(f"Unexpected error deleting automation {automation_id}")
            return {
                "success": False,
                "error": f"Failed to delete automation: {str(e)}"
            }
