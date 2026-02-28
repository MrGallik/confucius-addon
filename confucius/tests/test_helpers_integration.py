"""
Integration tests for HelperService — create, update, delete, and validation.

These tests run against a live Home Assistant instance.
Set SUPERVISOR_TOKEN (required) and HA_API_BASE (optional) before running.

Storage-backed helpers (input_*, timer, counter, schedule) support delete via API
and are cleaned up automatically in every test.

Config-flow helpers (template, group, utility_meter, etc.) cannot be deleted via the
HA Supervisor API proxy. Those tests create helpers with unique timestamped names so
repeated runs don't conflict. Clean them up manually via:
  HA UI → Settings → Devices & Services → Helpers → trash icon
"""

import time
import pytest


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def unique_name(prefix: str) -> str:
    """Return a name that is unique across test runs."""
    return f"{prefix}_{int(time.time())}"


# ---------------------------------------------------------------------------
# Storage-backed helpers: create → update → delete
# ---------------------------------------------------------------------------

class TestStorageHelperCreateUpdate:
    """
    For every storage-backed helper type: create → assert → update → assert → delete.
    Cleanup via delete runs in a finally block so it always executes even on failure.
    """

    def _run(self, helper_service, helper_type: str, create_config: dict, update_config: dict):
        name = unique_name(f"test_{helper_type}")
        entity_id = None
        try:
            result = helper_service.create_helper(helper_type, name, **create_config)
            assert result["success"] is True, f"Create failed: {result.get('error')}"
            entity_id = result.get("entity_id")
            assert entity_id is not None, "entity_id missing from create result"
            assert entity_id.startswith(f"{helper_type}."), (
                f"entity_id '{entity_id}' does not start with '{helper_type}.'"
            )

            update_result = helper_service.update_helper(entity_id, **update_config)
            assert update_result["success"] is True, f"Update failed: {update_result.get('error')}"
        finally:
            if entity_id:
                helper_service.delete_helper(entity_id)

    def test_input_button(self, helper_service):
        self._run(helper_service, "input_button", {}, {"icon": "mdi:bell"})

    def test_input_boolean(self, helper_service):
        self._run(helper_service, "input_boolean", {}, {"initial": True})

    def test_input_select(self, helper_service):
        self._run(
            helper_service,
            "input_select",
            {"options": ["a", "b", "c"]},
            {"options": ["x", "y"]},
        )

    def test_input_number(self, helper_service):
        self._run(
            helper_service,
            "input_number",
            {"min": 0, "max": 100},
            {"step": 5},
        )

    def test_input_text(self, helper_service):
        self._run(helper_service, "input_text", {}, {"max": 50})

    def test_input_datetime(self, helper_service):
        self._run(
            helper_service,
            "input_datetime",
            {"has_date": True, "has_time": False},
            {"has_time": True},
        )

    def test_timer(self, helper_service):
        self._run(helper_service, "timer", {}, {"duration": "00:05:00"})

    def test_counter(self, helper_service):
        self._run(helper_service, "counter", {}, {"step": 2})

    def test_schedule(self, helper_service):
        self._run(helper_service, "schedule", {}, {"icon": "mdi:calendar"})


# ---------------------------------------------------------------------------
# Config-flow helpers: create only (no API delete)
# ---------------------------------------------------------------------------

class TestConfigFlowHelperCreate:
    """
    Config-flow helpers cannot be deleted via the HA Supervisor API.
    Each test creates one helper with a unique timestamped name.

    MANUAL CLEANUP REQUIRED after running these tests:
      HA UI → Settings → Devices & Services → Helpers → trash icon
    """

    def _run(self, helper_service, helper_type: str, config: dict):
        name = unique_name(f"test_{helper_type}")
        result = helper_service.create_helper(helper_type, name, **config)
        assert result["success"] is True, f"Create failed for {helper_type}: {result.get('error')}"
        entry_id = result.get("entry_id")
        assert entry_id is not None, "entry_id missing from create result"
        assert len(entry_id) == 26, f"entry_id '{entry_id}' is not a 26-char ULID"

    def test_utility_meter(self, helper_service):
        self._run(helper_service, "utility_meter", {"source": "sensor.energy_today", "cycle": "monthly"})

    def test_derivative(self, helper_service):
        self._run(helper_service, "derivative", {"source": "sensor.energy_today", "time_window": {"hours": 0, "minutes": 0, "seconds": 0}})

    def test_min_max(self, helper_service):
        self._run(helper_service, "min_max", {"entity_ids": ["sensor.temp_1", "sensor.temp_2"], "type": "mean"})

    def test_threshold(self, helper_service):
        self._run(helper_service, "threshold", {"entity_id": "sensor.temperature", "upper": 30.0})

    def test_integration(self, helper_service):
        self._run(helper_service, "integration", {"source": "sensor.power"})

    def test_statistics(self, helper_service):
        self._run(helper_service, "statistics", {"entity_id": "sensor.temperature", "state_characteristic": "average_linear", "sampling_size": 20})

    def test_trend(self, helper_service):
        self._run(helper_service, "trend", {"entity_id": "sensor.temperature"})

    def test_random_sensor(self, helper_service):
        self._run(helper_service, "random_sensor", {})

    def test_filter(self, helper_service):
        self._run(
            helper_service,
            "filter",
            {"entity_id": "sensor.temperature", "filter": "lowpass"},
        )

    def test_tod(self, helper_service):
        self._run(helper_service, "tod", {"after_time": "07:00:00", "before_time": "23:00:00"})

    def test_generic_thermostat(self, helper_service):
        self._run(
            helper_service,
            "generic_thermostat",
            {"heater": "switch.heater", "target_sensor": "sensor.temperature", "ac_mode": False},
        )

    def test_generic_hygrostat(self, helper_service):
        self._run(
            helper_service,
            "generic_hygrostat",
            {"humidifier": "switch.humidifier", "target_sensor": "sensor.humidity", "device_class": "humidifier"},
        )


# ---------------------------------------------------------------------------
# Template helper sub-types: create only
# ---------------------------------------------------------------------------

class TestTemplateHelperCreate:
    """
    Spot-checks representative template sub-types covering various required-field patterns.

    MANUAL CLEANUP REQUIRED after running these tests.
    """

    def _run(self, helper_service, helper_type: str, config: dict):
        name = unique_name(f"test_{helper_type.replace('_', '')}")
        result = helper_service.create_helper(helper_type, name, **config)
        assert result["success"] is True, f"Create failed for {helper_type}: {result.get('error')}"
        entry_id = result.get("entry_id")
        assert entry_id is not None, "entry_id missing from create result"

    def test_template_sensor(self, helper_service):
        self._run(
            helper_service,
            "template_sensor",
            {"state": "{{ states('sensor.temperature') }}"},
        )

    def test_template_binary_sensor(self, helper_service):
        self._run(
            helper_service,
            "template_binary_sensor",
            {"state": "{{ is_state('binary_sensor.door', 'on') }}"},
        )

    def test_template_switch(self, helper_service):
        self._run(
            helper_service,
            "template_switch",
            {
                "turn_on": "{{ true }}",
                "turn_off": "{{ false }}",
            },
        )

    def test_template_light(self, helper_service):
        self._run(
            helper_service,
            "template_light",
            {
                "turn_on": "{{ true }}",
                "turn_off": "{{ false }}",
                "state": "{{ true }}",
            },
        )

    def test_template_number(self, helper_service):
        self._run(
            helper_service,
            "template_number",
            {
                "state": "{{ 42 }}",
                "set_value": "{{ value }}",
            },
        )

    def test_template_button(self, helper_service):
        self._run(
            helper_service,
            "template_button",
            {"press": "{{ true }}"},
        )


# ---------------------------------------------------------------------------
# Group and switch_as_x helpers: create only
# ---------------------------------------------------------------------------

class TestGroupAndSwitchAsXCreate:
    """
    MANUAL CLEANUP REQUIRED after running these tests.
    """

    def _run(self, helper_service, helper_type: str, config: dict):
        name = unique_name(f"test_{helper_type.replace('_', '')}")
        result = helper_service.create_helper(helper_type, name, **config)
        assert result["success"] is True, f"Create failed for {helper_type}: {result.get('error')}"
        entry_id = result.get("entry_id")
        assert entry_id is not None, "entry_id missing from create result"

    def test_group_light(self, helper_service):
        self._run(helper_service, "group_light", {"entities": ["light.living_room"]})

    def test_group_switch(self, helper_service):
        self._run(helper_service, "group_switch", {"entities": ["switch.fan"]})

    def test_switch_as_x_light(self, helper_service):
        self._run(
            helper_service,
            "switch_as_x_light",
            {"entity_id": "switch.my_switch", "target_domain": "light"},
        )


# ---------------------------------------------------------------------------
# Validation rejection: invalid configs must fail before hitting the API
# ---------------------------------------------------------------------------

class TestValidationRejectedBeforeAPI:
    """
    Confirms that invalid inputs are caught by the local validators and never
    reach the HA API. No cleanup needed — nothing is created.
    """

    def test_input_number_missing_min(self, helper_service):
        result = helper_service.create_helper("input_number", "test_missing_min", max=100)
        assert result["success"] is False
        assert "min" in result["error"]

    def test_input_select_missing_options(self, helper_service):
        result = helper_service.create_helper("input_select", "test_missing_options")
        assert result["success"] is False
        assert "options" in result["error"]

    def test_input_number_unknown_field(self, helper_service):
        result = helper_service.create_helper(
            "input_number", "test_unknown_field", min=0, max=10, foo="bar"
        )
        assert result["success"] is False
        assert "foo" in result["error"]

    def test_template_sensor_missing_state(self, helper_service):
        result = helper_service.create_helper("template_sensor", "test_missing_state")
        assert result["success"] is False
        assert "state" in result["error"]

    def test_utility_meter_missing_source(self, helper_service):
        result = helper_service.create_helper("utility_meter", "test_missing_source")
        assert result["success"] is False
        assert "source" in result["error"]

    def test_group_light_missing_entities(self, helper_service):
        result = helper_service.create_helper("group_light", "test_missing_entities")
        assert result["success"] is False
        assert "entities" in result["error"]

    def test_invalid_helper_type(self, helper_service):
        result = helper_service.create_helper("foobar", "test_invalid_type")
        assert result["success"] is False

    def test_empty_name(self, helper_service):
        result = helper_service.create_helper("input_boolean", "")
        assert result["success"] is False
        assert "name" in result["error"].lower() or "empty" in result["error"].lower()
