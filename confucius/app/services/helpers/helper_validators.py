"""
Validation functions and constants for Home Assistant helper entities.
All functions are pure (no external dependencies).
"""

import re
from typing import Dict


# Storage-backed helper types - managed via WebSocket API
STORAGE_BACKED_TYPES = [
    'input_button',   # Momentary button trigger
    'input_boolean',  # On/off toggle
    'input_select',   # Dropdown selector
    'input_number',   # Numeric value slider/box
    'input_text',     # Text input field
    'input_datetime', # Date and/or time picker
    'timer',          # Countdown timer
    'counter',        # Integer counter with step
    'schedule',       # Weekly time-block schedule
]

# Config Entry Flow helper types (use REST API config flows)
CONFIG_FLOW_TYPES = [
    'template',           # Template entities (16 sub-types) - has menu step
    'group',              # Entity grouping (multiple entity types) - has menu step
    'utility_meter',      # Metering and billing cycles
    'derivative',         # Rate of change calculations
    'min_max',            # Min/max/mean aggregation
    'threshold',          # Threshold detection binary sensor
    'integration',        # Riemann sum integral
    'statistics',         # Statistical calculations
    'trend',              # Trend detection binary sensor
    'random',             # Random number generation
    'filter',             # Signal filtering/smoothing
    'tod',                # Time of day binary sensor
    'generic_thermostat', # Virtual thermostat climate
    'generic_hygrostat',  # Virtual humidity control
    'switch_as_x',        # Convert switch to other device type - has menu step
]

# Helpers with menu steps (require sub-type selection before configuration)
MENU_STEP_HELPERS = ['template', 'group', 'switch_as_x', 'random']

# Template entity domains (entities created by template helpers)
TEMPLATE_ENTITY_DOMAINS = [
    'sensor', 'binary_sensor', 'switch', 'light', 'cover', 'fan',
    'lock', 'button', 'number', 'select', 'image', 'vacuum',
    'weather', 'alarm_control_panel', 'event', 'update'
]

# Template sub-types supported via config flows
TEMPLATE_TYPES = [
    'alarm_control_panel', 'binary_sensor', 'button', 'cover', 'event',
    'fan', 'image', 'light', 'lock', 'number', 'select', 'sensor',
    'switch', 'update', 'vacuum', 'weather'
]

# Group sub-types (entity domains that can be grouped)
GROUP_TYPES = ['binary_sensor', 'cover', 'event', 'fan', 'light', 'lock', 'media_player', 'switch']

# Switch as X sub-types (what a switch can be converted to)
SWITCH_AS_X_TYPES = ['cover', 'fan', 'light', 'lock', 'siren', 'valve']


# Field specs per storage-backed helper type.
# 'required': must be present on create (skipped for updates).
# 'optional': documented accepted fields (not enforced, informational).
# 'name' is excluded — it is validated separately by validate_helper_name.
_STORAGE_SPECS: Dict[str, Dict] = {
    'input_button': {
        'optional': ['icon', 'hide_state'],
    },
    'input_boolean': {
        'optional': ['icon', 'initial'],
    },
    'input_select': {
        'required': ['options'],
        'optional': ['icon', 'initial'],
    },
    'input_number': {
        'required': ['min', 'max'],
        'optional': ['step', 'initial', 'icon', 'unit_of_measurement', 'mode'],
    },
    'input_text': {
        'optional': ['min', 'max', 'initial', 'pattern', 'mode', 'icon'],
    },
    'input_datetime': {
        # Requires at least has_date: true or has_time: true — enforced at value-validation level when added.
        'optional': ['has_date', 'has_time', 'initial', 'icon'],
    },
    'timer': {
        'optional': ['duration', 'icon', 'restore'],
    },
    'counter': {
        'optional': ['initial', 'step', 'minimum', 'maximum', 'icon', 'restore'],
    },
    'schedule': {
        'optional': ['icon'],
    },
}

# Field specs for config-flow helper types (template, group, switch_as_x handled separately).
# 'required': must be present on create.
# 'optional': documented accepted fields (not enforced, informational).
# 'name' is excluded — handled by validate_helper_name.
_CONFIG_FLOW_SPECS: Dict[str, Dict] = {
    'utility_meter': {
        'required': ['source', 'cycle'],
        'optional': ['offset', 'tariffs', 'net_consumption', 'delta_values', 'periodically_resetting'],
    },
    'derivative': {
        'required': ['source', 'time_window'],
        # time_window must be a dict: {"hours": 0, "minutes": 0, "seconds": 0}
        'optional': ['unit_prefix', 'unit_time', 'round'],
    },
    'min_max': {
        'required': ['entity_ids', 'type'],
        'optional': ['round'],
    },
    'threshold': {
        'required': ['entity_id'],
        # Also requires at least one of: upper, lower — enforced at value-validation level when added.
        'optional': ['upper', 'lower', 'hysteresis'],
    },
    'integration': {
        'required': ['source'],
        'optional': ['method', 'unit_prefix', 'unit_time', 'round', 'max_sub_interval'],
    },
    'statistics': {
        'required': ['entity_id', 'state_characteristic'],
        # Also requires at least one of: sampling_size, max_age — enforced by HA form.
        'optional': ['sampling_size', 'max_age', 'keep_last_sample', 'percentile', 'precision'],
    },
    'trend': {
        'required': ['entity_id'],
        'optional': ['invert', 'sample_duration', 'max_samples', 'min_gradient'],
    },
    'filter': {
        'required': ['entity_id', 'filter'],
        'optional': ['window_size', 'precision'],
    },
    'tod': {
        'required': ['after_time', 'before_time'],
        'optional': ['after_offset', 'before_offset'],
    },
    'generic_thermostat': {
        'required': ['heater', 'target_sensor', 'ac_mode'],
        'optional': ['min_temp', 'max_temp', 'target_temp', 'min_cycle_duration',
                     'cold_tolerance', 'hot_tolerance', 'keep_alive'],
    },
    'generic_hygrostat': {
        'required': ['humidifier', 'target_sensor', 'device_class'],
        'optional': ['target_humidity', 'min_humidity', 'max_humidity',
                     'dry_tolerance', 'wet_tolerance', 'min_cycle_duration'],
    },
}

# Field specs for template helper sub-types.
# 'required': must be present on create.
# 'optional': documented accepted fields (not enforced, informational).
# 'name' is excluded — handled by validate_helper_name.
_TEMPLATE_SPECS: Dict[str, Dict] = {
    'binary_sensor': {
        'required': ['state'],
        'optional': ['device_class', 'delay_on', 'delay_off', 'auto_off'],
    },
    'sensor': {
        'required': ['state'],
        'optional': ['unit_of_measurement', 'device_class', 'state_class'],
    },
    'button': {
        'required': ['press'],
        'optional': ['icon', 'device_class', 'hide_state'],
    },
    'switch': {
        'required': ['turn_on', 'turn_off'],
        'optional': ['state', 'icon'],
    },
    'light': {
        'required': ['turn_on', 'turn_off', 'state'],
        'optional': ['brightness', 'color', 'effect_list'],
    },
    'cover': {
        'required': ['open_cover', 'close_cover'],
        'optional': ['stop_cover', 'state', 'position', 'tilt'],
    },
    'fan': {
        'required': ['turn_on', 'turn_off'],
        'optional': ['state', 'speed', 'direction', 'oscillating'],
    },
    'alarm_control_panel': {
        'optional': ['state', 'arm_away', 'arm_home', 'arm_night', 'arm_vacation',
                     'arm_custom_bypass', 'disarm', 'code_format', 'code_arm_required'],
    },
    'lock': {
        'required': ['lock', 'unlock'],
        'optional': ['state'],
    },
    'number': {
        'required': ['state', 'set_value'],
        'optional': ['min', 'max', 'step'],
    },
    'select': {
        'required': ['options', 'state', 'select_option'],
        'optional': [],
    },
    'image': {
        'required': ['url'],
        'optional': ['verify_ssl'],
    },
    'update': {
        'optional': ['state', 'install', 'latest_version', 'release_url'],
    },
    'vacuum': {
        'required': ['start', 'stop', 'return_to_base'],
        'optional': ['state', 'battery_level'],
    },
    'weather': {
        'required': ['condition'],
        'optional': ['temperature', 'humidity', 'wind_speed', 'forecast'],
    },
    'event': {
        'required': ['event_type'],
        'optional': ['event_attributes'],
    },
}

# Field specs for group and switch_as_x sub-types.
# 'name' is excluded — handled by validate_helper_name.
_MENU_STEP_SPECS: Dict[str, Dict] = {
    'group': {
        'required': ['entities'],
        'optional': ['hide_members', 'all'],
    },
    'switch_as_x': {
        'required': ['entity_id', 'target_domain'],
        'optional': ['invert'],
    },
}

def _validate_spec(spec: Dict, config: Dict, label: str, is_update: bool = False) -> Dict:
    """
    Validate a config dict against a spec with 'required' and 'optional' field lists.

    Args:
        spec: Spec dict with optional 'required' and 'optional' lists
        config: Configuration to validate
        label: Human-readable type name for error messages
        is_update: If True, required fields are not enforced

    Returns:
        dict: {"valid": True} or {"valid": False, "error": "..."}
    """
    if not is_update:
        for field in spec.get('required', []):
            if field not in config:
                return {"valid": False, "error": f"'{field}' is required for {label}"}

    allowed = set(spec.get('required', [])) | set(spec.get('optional', []))
    for field in config:
        if field not in allowed:
            return {"valid": False, "error": f"Unknown field '{field}' for {label}"}

    return {"valid": True}

def resolve_helper_type(helper_type: str) -> Dict:
    """
    Parse a helper_type string and determine its backend, domain, and optional sub_type.

    Args:
        helper_type: e.g. 'input_boolean', 'template_sensor', 'group_light', 'utility_meter'

    Returns:
        dict: {"backend": "storage"|"config_flow", "domain": str, "sub_type": str|None}
              or {"error": "..."} if the type is unrecognised
    """
    # Check if it is a menu-step helper with a sub_type prefix (e.g. template_sensor)
    for menu_type in MENU_STEP_HELPERS:
        if helper_type.startswith(f"{menu_type}_"):
            sub_type = helper_type[len(menu_type) + 1:]
            return {"backend": "config_flow", "domain": menu_type, "sub_type": sub_type}

    if helper_type in STORAGE_BACKED_TYPES:
        return {"backend": "storage", "domain": helper_type, "sub_type": None}

    if helper_type in CONFIG_FLOW_TYPES:
        return {"backend": "config_flow", "domain": helper_type, "sub_type": None}

    menu_examples = [f"{m}_<subtype>" for m in MENU_STEP_HELPERS]
    return {
        "error": (
            f"Unsupported helper type: '{helper_type}'. "
            f"Storage-backed: {', '.join(STORAGE_BACKED_TYPES)}. "
            f"Config-flow: {', '.join(CONFIG_FLOW_TYPES)}. "
            f"Menu sub-types: {', '.join(menu_examples)} (e.g. template_sensor, group_light)."
        )
    }


_VALID_NAME_RE = re.compile(r'[a-zA-Z0-9]')


def validate_helper_name(name) -> Dict:
    """
    Validate a helper name.
    Returns {"valid": True} or {"valid": False, "error": "..."}.
    """
    if not name or not isinstance(name, str) or not name.strip():
        return {"valid": False, "error": "Helper name is required and cannot be empty"}
    if len(name) > 100:
        return {"valid": False, "error": "Helper name too long (max 100 characters)"}
    if not _VALID_NAME_RE.search(name):
        return {"valid": False, "error": "Helper name must contain at least one letter or digit"}
    return {"valid": True}


def validate_helper_subtype(domain: str, sub_type: str) -> Dict:
    """
    Validate a sub_type for menu-step helpers (template, group, switch_as_x).
    Returns {"valid": True} or {"valid": False, "error": "..."}.
    """
    if domain == 'template' and sub_type not in TEMPLATE_TYPES:
        return {"valid": False, "error": f"Invalid template type: '{sub_type}'. Supported: {', '.join(TEMPLATE_TYPES)}"}
    if domain == 'group' and sub_type not in GROUP_TYPES:
        return {"valid": False, "error": f"Invalid group type: '{sub_type}'. Supported: {', '.join(GROUP_TYPES)}"}
    if domain == 'switch_as_x' and sub_type not in SWITCH_AS_X_TYPES:
        return {"valid": False, "error": f"Invalid switch_as_x type: '{sub_type}'. Supported: {', '.join(SWITCH_AS_X_TYPES)}"}
    return {"valid": True}


def validate_helper_create(helper_type: str, name: str, config: Dict) -> Dict:
    """
    Run all static pre-flight checks for creating a helper.
    Does not make any HA API calls (no duplicate check).

    Returns:
        dict: {"valid": True, "resolved": {"backend": ..., "domain": ..., "sub_type": ...}}
              or {"valid": False, "error": "..."}
    """
    resolved = resolve_helper_type(helper_type)
    if "error" in resolved:
        return {"valid": False, "error": resolved["error"]}

    name_result = validate_helper_name(name)
    if not name_result["valid"]:
        return name_result

    backend = resolved["backend"]
    domain = resolved["domain"]
    sub_type = resolved["sub_type"]

    if backend == "storage":
        spec = _STORAGE_SPECS.get(domain, {})
        result = _validate_spec(spec, config, domain)
    elif sub_type is not None:
        subtype_result = validate_helper_subtype(domain, sub_type)
        if not subtype_result["valid"]:
            return subtype_result
        if domain == 'template':
            spec = _TEMPLATE_SPECS.get(sub_type, {})
            result = _validate_spec(spec, config, f"template {sub_type}")
        else:
            spec = _MENU_STEP_SPECS.get(domain, {})
            result = _validate_spec(spec, config, domain)
    else:
        spec = _CONFIG_FLOW_SPECS.get(domain, {})
        result = _validate_spec(spec, config, domain)

    if not result["valid"]:
        return result
    return {"valid": True, "resolved": resolved}


def validate_helper_update(entity_id: str, updates: Dict) -> Dict:
    """
    Run all static pre-flight checks for updating a helper.
    Does not make any HA API calls.

    Returns:
        dict: {"valid": True, "backend": "storage"|"config_flow"}
              or {"valid": False, "error": "..."}
    """
    if not entity_id:
        return {"valid": False, "error": "entity_id is required"}

    if not updates:
        return {"valid": False, "error": "At least one field to update must be provided"}

    # Config-flow helper: 26-char ULID (no dots)
    if '.' not in entity_id:
        if len(entity_id) != 26:
            return {
                "valid": False,
                "error": f"Invalid entry_id '{entity_id}'. Config-flow helpers use a 26-character ULID."
            }
        return {"valid": True, "backend": "config_flow"}

    # Storage-backed helper: domain.name format
    parts = entity_id.split('.')
    if len(parts) != 2:
        return {"valid": False, "error": f"Invalid entity_id format: '{entity_id}'. Expected 'domain.name'"}

    helper_type = parts[0]
    if helper_type not in STORAGE_BACKED_TYPES:
        return {"valid": False, "error": f"Not a supported storage-backed helper type: '{helper_type}'"}

    spec = _STORAGE_SPECS.get(helper_type, {})
    result = _validate_spec(spec, updates, helper_type, is_update=True)
    if not result["valid"]:
        return result

    return {"valid": True, "backend": "storage"}
