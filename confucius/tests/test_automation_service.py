"""
Unit tests for AutomationService — validation, ID generation, key normalization.

These tests use a mocked rest_client and do NOT require a live Home Assistant instance.

Run from the project root:
  pytest tests/test_automation_service.py -v
"""

from unittest.mock import MagicMock, patch
import pytest

from app.services.automation.automation_service import AutomationService


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def mock_rest_client():
    client = MagicMock()
    # get_automation_config raises by default (automation does not exist)
    client.get_automation_config.side_effect = Exception("404 Not Found")
    client.create_automation.return_value = {"result": "ok"}
    return client


@pytest.fixture
def service(mock_rest_client):
    return AutomationService(mock_rest_client)


# ---------------------------------------------------------------------------
# _generate_id
# ---------------------------------------------------------------------------

class TestGenerateId:
    def test_basic_alias(self, service):
        assert service._generate_id("Turn on lights") == "turn_on_lights"

    def test_special_chars_stripped(self, service):
        assert service._generate_id("Lights @ Home!") == "lights_home"

    def test_empty_alias_fallback(self, service):
        assert service._generate_id("") == "automation"

    def test_hyphens_become_underscores(self, service):
        assert service._generate_id("front-door-alert") == "front_door_alert"

    def test_consecutive_underscores_collapsed(self, service):
        result = service._generate_id("lights   on")
        assert "__" not in result


# ---------------------------------------------------------------------------
# _validate_automation_config — trigger validation
# ---------------------------------------------------------------------------

VALID_TRIGGER = [{"platform": "state", "entity_id": "light.living_room", "to": "on"}]
VALID_ACTION = [{"service": "light.turn_off", "target": {"entity_id": "light.living_room"}}]


class TestValidateTriggers:
    def test_valid_config_returns_none(self, service):
        error = service._validate_automation_config(trigger=VALID_TRIGGER, action=VALID_ACTION)
        assert error is None

    def test_empty_trigger_list(self, service):
        error = service._validate_automation_config(trigger=[], action=VALID_ACTION)
        assert error is not None
        assert "non-empty" in error.lower()

    def test_trigger_not_list(self, service):
        error = service._validate_automation_config(trigger="state", action=VALID_ACTION)
        assert error is not None

    def test_trigger_is_none(self, service):
        error = service._validate_automation_config(trigger=None, action=VALID_ACTION)
        assert error is not None

    def test_trigger_item_not_dict(self, service):
        error = service._validate_automation_config(
            trigger=["state"], action=VALID_ACTION
        )
        assert error is not None
        assert "object/dict" in error

    def test_trigger_missing_platform_key(self, service):
        bad_trigger = [{"entity_id": "light.living_room", "to": "on"}]
        error = service._validate_automation_config(trigger=bad_trigger, action=VALID_ACTION)
        assert error is not None
        assert "platform" in error

    def test_trigger_with_service_key_instead_of_platform(self, service):
        # Common AI mistake: using 'service' in trigger instead of 'platform'
        bad_trigger = [{"service": "light.turn_on", "entity_id": "light.living_room"}]
        error = service._validate_automation_config(trigger=bad_trigger, action=VALID_ACTION)
        assert error is not None
        assert "platform" in error

    def test_plural_triggers_accepted(self, service):
        error = service._validate_automation_config(triggers=VALID_TRIGGER, action=VALID_ACTION)
        assert error is None


# ---------------------------------------------------------------------------
# _validate_automation_config — action validation
# ---------------------------------------------------------------------------

class TestValidateActions:
    def test_empty_action_list(self, service):
        error = service._validate_automation_config(trigger=VALID_TRIGGER, action=[])
        assert error is not None
        assert "non-empty" in error.lower()

    def test_action_item_not_dict(self, service):
        error = service._validate_automation_config(
            trigger=VALID_TRIGGER, action=["light.turn_on"]
        )
        assert error is not None
        assert "object/dict" in error

    def test_action_missing_valid_key(self, service):
        # Dict with no recognized action key
        bad_action = [{"mode": "restart", "description": "something"}]
        error = service._validate_automation_config(trigger=VALID_TRIGGER, action=bad_action)
        assert error is not None
        assert "recognized action key" in error

    def test_action_with_choose_key_valid(self, service):
        choose_action = [{"choose": [{"conditions": [], "sequence": []}]}]
        error = service._validate_automation_config(trigger=VALID_TRIGGER, action=choose_action)
        assert error is None

    def test_action_with_delay_key_valid(self, service):
        delay_action = [{"delay": "00:00:05"}]
        error = service._validate_automation_config(trigger=VALID_TRIGGER, action=delay_action)
        assert error is None

    def test_plural_actions_accepted(self, service):
        error = service._validate_automation_config(trigger=VALID_TRIGGER, actions=VALID_ACTION)
        assert error is None


# ---------------------------------------------------------------------------
# _validate_automation_config — condition validation
# ---------------------------------------------------------------------------

class TestValidateConditions:
    def test_no_conditions_valid(self, service):
        error = service._validate_automation_config(trigger=VALID_TRIGGER, action=VALID_ACTION)
        assert error is None

    def test_valid_conditions(self, service):
        conditions = [{"condition": "state", "entity_id": "sun.sun", "state": "above_horizon"}]
        error = service._validate_automation_config(
            trigger=VALID_TRIGGER, action=VALID_ACTION, condition=conditions
        )
        assert error is None

    def test_conditions_not_a_list(self, service):
        error = service._validate_automation_config(
            trigger=VALID_TRIGGER, action=VALID_ACTION,
            condition={"condition": "state"}
        )
        assert error is not None
        assert "list" in error.lower()

    def test_condition_item_not_dict(self, service):
        error = service._validate_automation_config(
            trigger=VALID_TRIGGER, action=VALID_ACTION,
            condition=["state"]
        )
        assert error is not None
        assert "object/dict" in error


# ---------------------------------------------------------------------------
# _validate_automation_config — mode validation
# ---------------------------------------------------------------------------

class TestValidateMode:
    def test_valid_mode_single(self, service):
        error = service._validate_automation_config(
            trigger=VALID_TRIGGER, action=VALID_ACTION, mode="single"
        )
        assert error is None

    def test_invalid_mode(self, service):
        error = service._validate_automation_config(
            trigger=VALID_TRIGGER, action=VALID_ACTION, mode="invalid_mode"
        )
        assert error is not None
        assert "single" in error


# ---------------------------------------------------------------------------
# create_automation — key normalization
# ---------------------------------------------------------------------------

class TestCreateAutomation:
    def test_create_with_singular_keys(self, service, mock_rest_client):
        result = service.create_automation(
            alias="Test Automation",
            trigger=VALID_TRIGGER,
            action=VALID_ACTION,
        )
        assert result["success"] is True
        assert "entity_id" in result
        mock_rest_client.create_automation.assert_called_once()

    def test_create_assigns_correct_entity_id(self, service):
        result = service.create_automation(
            alias="Morning Lights",
            trigger=VALID_TRIGGER,
            action=VALID_ACTION,
        )
        assert result["success"] is True
        assert result["entity_id"].startswith("automation.")
        assert "morning_lights" in result["entity_id"]

    def test_create_returns_error_on_invalid_trigger(self, service):
        bad_trigger = [{"entity_id": "light.living_room"}]  # missing 'platform'
        result = service.create_automation(
            alias="Bad Trigger",
            trigger=bad_trigger,
            action=VALID_ACTION,
        )
        assert result["success"] is False
        assert "platform" in result["error"]

    def test_create_returns_error_on_invalid_action(self, service):
        bad_action = [{"mode": "restart"}]  # no valid action key
        result = service.create_automation(
            alias="Bad Action",
            trigger=VALID_TRIGGER,
            action=bad_action,
        )
        assert result["success"] is False
        assert "recognized action key" in result["error"]

    def test_create_appends_suffix_when_id_exists(self, service, mock_rest_client):
        # Simulate existing automation (no exception = it exists)
        mock_rest_client.get_automation_config.side_effect = None
        mock_rest_client.get_automation_config.return_value = {"alias": "existing"}

        result = service.create_automation(
            alias="Existing Name",
            trigger=VALID_TRIGGER,
            action=VALID_ACTION,
        )
        assert result["success"] is True
        # ID should have a suffix appended (not just the base slug)
        assert result["id"] != "existing_name"
        assert result["id"].startswith("existing_name_")
