"""
Tool schemas for OpenAI function calling.
Defines entity control tools and helper management tools.
"""

def get_entity_tool_schemas():
    """Returns the 3 essential entity control tools"""
    return [
        {
            "type": "function",
            "function": {
                "name": "search_entities",
                "description": "Search for Home Assistant entities by name, area, or domain. IMPORTANT: If query is empty and domains are specified, returns ALL entities in those domains (useful when user says 'light in dorm room' but entity is just named 'Light'). Entities include area information when available.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Search query to match against entity names AND area names (e.g., 'dorm' will match entities in 'Dorm room' area). Leave EMPTY to get all entities in specified domains - this is useful when you need to see all lights/switches/etc."
                        },
                        "domains": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Filter by domains like ['light', 'switch', 'climate']. ALWAYS specify this to narrow results. Common domains: light, switch, sensor, binary_sensor, climate, cover, fan, media_player."
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Maximum results to return. Default: 50 (increased to handle more entities)",
                            "default": 50
                        }
                    },
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "get_entity_details",
                "description": "Get detailed information about a specific entity including its current state and available attributes.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "entity_id": {
                            "type": "string",
                            "description": "The entity ID (e.g., 'light.living_room')"
                        }
                    },
                    "required": ["entity_id"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "control_entity",
                "description": "Control an entity by calling a service. Use this to turn on/off devices, set values, etc.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "entity_id": {
                            "type": "string",
                            "description": "The entity to control (e.g., 'light.living_room')"
                        },
                        "service": {
                            "type": "string",
                            "description": "Service to call in 'domain.service' format (e.g., 'light.turn_on', 'switch.toggle')"
                        },
                        "service_data": {
                            "type": "object",
                            "description": "Optional parameters (e.g., {'brightness': 255} for lights)",
                            "additionalProperties": True
                        }
                    },
                    "required": ["entity_id", "service"]
                }
            }
        }
    ]


def get_helper_tool_schemas():
    """Returns the 6 helper management tools"""
    return [
        {
            "type": "function",
            "function": {
                "name": "create_helper",
                "description": """Create a new helper entity in Home Assistant. Helpers are special entities for storing state, values, or user input.

STORAGE-BACKED HELPERS (WebSocket API):

Interactive Inputs:
- input_button: Trigger button for automations
- input_boolean: On/off toggle switch (e.g., 'Vacation Mode', 'Guest Mode')
- input_number: Numeric value with optional min/max (e.g., 'Temperature Threshold', 'Brightness Level')
- input_text: Text input field (e.g., 'Notification Message', 'Device Name')
- input_select: Dropdown list with predefined options (e.g., 'House Mode', 'Alarm State')
- input_datetime: Date and/or time picker (e.g., 'Wake Up Time', 'Vacation Start Date')

Logic & Time:
- timer: Countdown timer with duration (e.g., 'Cooking Timer', 'Laundry Timer')
- counter: Numeric counter with increment/decrement (e.g., 'Door Opens', 'Event Counter')
- schedule: Weekly schedule with time blocks (e.g., 'Work Schedule', 'Heating Schedule')

CONFIG FLOW HELPERS (Config Flow API):

Calculation & Statistics:
- utility_meter: Track utility usage over periods (e.g., daily/weekly energy usage)
- derivative: Calculate rate of change (e.g., power from energy sensor)
- integration: Riemann sum integral (e.g., energy from power sensor)
- statistics: Statistical calculations (min, max, mean, etc.)
- min_max: Aggregate min/max/mean from multiple sensors
- threshold: Binary sensor that turns on when value crosses threshold
- trend: Binary sensor based on trend detection
- filter: Smooth sensor values with filtering algorithms
- random: Generate random numbers

Time & Scheduling:
- tod: Time of Day binary sensor (on during specific hours)
- generic_thermostat: Virtual thermostat controlling heating/cooling
- generic_hygrostat: Virtual humidity control

Entity Grouping:
- group_binary_sensor: Group binary sensors together
- group_cover: Group covers together
- group_fan: Group fans together
- group_light: Group lights together
- group_lock: Group locks together
- group_media_player: Group media players together
- group_switch: Group switches together

Entity Conversion:
- switch_as_x_cover: Convert switch to cover
- switch_as_x_fan: Convert switch to fan
- switch_as_x_light: Convert switch to light
- switch_as_x_lock: Convert switch to lock
- switch_as_x_siren: Convert switch to siren
- switch_as_x_valve: Convert switch to valve

TEMPLATE HELPERS (Config Flow API):
Template helpers derive their values from Jinja2 templates. Prefix with 'template_':
- template_sensor: Template sensor with custom state value
- template_binary_sensor: On/off template sensor (e.g., 'Any Door Open')
- template_switch: Template switch with on/off actions
- template_light: Template light with brightness/color control
- template_cover: Template cover with open/close actions
- template_fan: Template fan with on/off and speed
- template_lock: Template lock with lock/unlock actions
- template_button: Template button with press action
- template_number: Template number with set_value action
- template_select: Template select with options
- template_alarm_control_panel: Template alarm panel
- template_image: Template image from URL
- template_event: Template event entity
- template_update: Template update entity
- template_vacuum: Template vacuum
- template_weather: Template weather entity

EXAMPLES:
1. Utility meter: create_helper(helper_type="utility_meter", name="Daily Energy", source="sensor.energy", cycle="daily")
2. Derivative: create_helper(helper_type="derivative", name="Power Usage", source="sensor.energy", unit_time="h")
3. Group lights: create_helper(helper_type="group_light", name="All Bedroom Lights", entities=["light.bedroom_1", "light.bedroom_2"])
4. Threshold: create_helper(helper_type="threshold", name="High Temp Alert", entity_id="sensor.temperature", lower=25)
5. Template sensor: create_helper(helper_type="template_sensor", name="Avg Temp", state="{{ (states('sensor.temp1')|float + states('sensor.temp2')|float) / 2 }}")

The helper will be created immediately and available for use in automations and scripts.""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "helper_type": {
                            "type": "string",
                            "enum": [
                                "input_button", "input_boolean", "input_number", "input_text",
                                "input_select", "input_datetime", "timer", "counter", "schedule",
                                "utility_meter", "derivative", "integration", "statistics",
                                "min_max", "threshold", "trend", "filter",
                                "tod", "generic_thermostat", "generic_hygrostat",
                                "group_binary_sensor", "group_cover", "group_fan", "group_light",
                                "group_lock", "group_media_player", "group_switch",
                                "switch_as_x_cover", "switch_as_x_fan", "switch_as_x_light",
                                "switch_as_x_lock", "switch_as_x_siren", "switch_as_x_valve",
                                "random_sensor", "random_binary_sensor",
                                "template_sensor", "template_binary_sensor", "template_switch",
                                "template_light", "template_cover", "template_fan", "template_lock",
                                "template_button", "template_number", "template_select",
                                "template_alarm_control_panel", "template_image", "template_event",
                                "template_update", "template_vacuum", "template_weather"
                            ],
                            "description": "Type of helper to create. See description for full list of helper types and their uses."
                        },
                        "name": {
                            "type": "string",
                            "description": "Friendly name displayed in UI (e.g., 'Vacation Mode', 'Temperature Threshold'). Will be converted to entity_id automatically."
                        },
                        "icon": {
                            "type": "string",
                            "description": "Material Design Icon (e.g., 'mdi:home', 'mdi:thermometer'). Browse icons at materialdesignicons.com"
                        },
                        "initial": {
                            "description": "Initial value when Home Assistant starts. Type depends on helper_type: boolean for input_boolean, number for input_number, string for input_text/input_select"
                        },
                        "min": {
                            "type": "number",
                            "description": "[input_number only] Minimum allowed value"
                        },
                        "max": {
                            "type": "number",
                            "description": "[input_number only] Maximum allowed value"
                        },
                        "step": {
                            "type": "number",
                            "description": "[input_number only] Step increment (default: 1)"
                        },
                        "mode": {
                            "type": "string",
                            "description": "[input_number] Display mode: 'box' (default) or 'slider'. [input_text] Input mode: 'text' (default) or 'password'"
                        },
                        "unit_of_measurement": {
                            "type": "string",
                            "description": "[input_number only] Unit to display (e.g., '°C', '%', 'lux')"
                        },
                        "options": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "[input_select only] REQUIRED. List of options for dropdown (e.g., ['Home', 'Away', 'Vacation'])"
                        },
                        "pattern": {
                            "type": "string",
                            "description": "[input_text only] Regex pattern for validation"
                        },
                        "has_date": {
                            "type": "boolean",
                            "description": "[input_datetime only] Include date picker (at least one of has_date or has_time must be true)"
                        },
                        "has_time": {
                            "type": "boolean",
                            "description": "[input_datetime only] Include time picker (at least one of has_date or has_time must be true)"
                        },
                        "duration": {
                            "type": "string",
                            "description": "[TIMER ONLY - REQUIRED] Timer duration in HH:MM:SS format (e.g., '00:05:00' for 5 minutes, '01:30:00' for 1.5 hours) OR integer seconds. REQUIRED for timer helpers."
                        },
                        "restore": {
                            "type": "boolean",
                            "description": "[TIMER ONLY] Restore timer state after Home Assistant restart. Default: false."
                        },
                        "minimum": {
                            "type": "integer",
                            "description": "[COUNTER ONLY] Minimum allowed counter value. Optional."
                        },
                        "maximum": {
                            "type": "integer",
                            "description": "[COUNTER ONLY] Maximum allowed counter value. Must be greater than minimum. Optional."
                        },
                        "monday": {
                            "type": "array",
                            "items": {"type": "object"},
                            "description": "[SCHEDULE ONLY] Time blocks for Monday. Array of objects with 'from' and 'to' in HH:MM:SS format. Example: [{'from': '09:00:00', 'to': '17:00:00'}]"
                        },
                        "tuesday": {
                            "type": "array",
                            "items": {"type": "object"},
                            "description": "[SCHEDULE ONLY] Time blocks for Tuesday. Same format as monday."
                        },
                        "wednesday": {
                            "type": "array",
                            "items": {"type": "object"},
                            "description": "[SCHEDULE ONLY] Time blocks for Wednesday. Same format as monday."
                        },
                        "thursday": {
                            "type": "array",
                            "items": {"type": "object"},
                            "description": "[SCHEDULE ONLY] Time blocks for Thursday. Same format as monday."
                        },
                        "friday": {
                            "type": "array",
                            "items": {"type": "object"},
                            "description": "[SCHEDULE ONLY] Time blocks for Friday. Same format as monday."
                        },
                        "saturday": {
                            "type": "array",
                            "items": {"type": "object"},
                            "description": "[SCHEDULE ONLY] Time blocks for Saturday. Same format as monday."
                        },
                        "sunday": {
                            "type": "array",
                            "items": {"type": "object"},
                            "description": "[SCHEDULE ONLY] Time blocks for Sunday. Same format as monday."
                        },
                        "after_time": {
                            "type": "string",
                            "description": "[TOD ONLY - REQUIRED] Start time in HH:MM:SS format. Example: '06:00:00' or '08:00:00'"
                        },
                        "before_time": {
                            "type": "string",
                            "description": "[TOD ONLY - REQUIRED] End time in HH:MM:SS format. Example: '22:00:00' or '20:00:00'"
                        },
                        "entity_id": {
                            "type": "string",
                            "description": "[THRESHOLD/TREND/FILTER/SWITCH_AS_X ONLY - REQUIRED] Source entity_id. For THRESHOLD/TREND/FILTER: sensor to monitor. For SWITCH_AS_X: switch entity to convert (e.g., 'switch.smart_plug')"
                        },
                        "lower": {
                            "type": "number",
                            "description": "[THRESHOLD ONLY] Lower threshold value. At least one of lower/upper required."
                        },
                        "upper": {
                            "type": "number",
                            "description": "[THRESHOLD ONLY] Upper threshold value. At least one of lower/upper required."
                        },
                        "hysteresis": {
                            "type": "number",
                            "description": "[THRESHOLD ONLY] Hysteresis value to prevent rapid switching (default: 0.0)"
                        },
                        "source": {
                            "type": "string",
                            "description": "[DERIVATIVE/STATISTICS/INTEGRATION/UTILITY_METER ONLY - REQUIRED] Source entity_id providing numeric readings"
                        },
                        "time_window": {
                            "type": "object",
                            "description": "[DERIVATIVE ONLY - REQUIRED] Time window for derivative calculation as object. Example: {\"seconds\": 60} or {\"minutes\": 5} or {\"hours\": 1}",
                            "additionalProperties": True
                        },
                        "entity_ids": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "[MIN_MAX ONLY - REQUIRED] List of entity_ids to combine (e.g., ['sensor.temp1', 'sensor.temp2'])"
                        },
                        "type": {
                            "type": "string",
                            "enum": ["min", "max", "mean", "median", "last", "range", "sum"],
                            "description": "[MIN_MAX ONLY - REQUIRED] Type of calculation: min, max, mean, median, last, range, or sum"
                        },
                        "round_digits": {
                            "type": "integer",
                            "description": "[MIN_MAX/STATISTICS ONLY] Number of decimal places to round to"
                        },
                        "state_characteristic": {
                            "type": "string",
                            "description": "[STATISTICS ONLY] Statistical characteristic: mean, median, min, max, stdev, variance, total, etc."
                        },
                        "sampling_size": {
                            "type": "integer",
                            "description": "[STATISTICS ONLY] Maximum number of samples to store"
                        },
                        "max_age": {
                            "type": "string",
                            "description": "[STATISTICS ONLY] Maximum age of samples (e.g., '01:00:00' for 1 hour)"
                        },
                        "method": {
                            "type": "string",
                            "enum": ["trapezoidal", "left", "right"],
                            "description": "[INTEGRATION ONLY] Riemann sum method: trapezoidal (default), left, or right"
                        },
                        "unit_prefix": {
                            "type": "string",
                            "description": "[INTEGRATION ONLY] Unit prefix for result (e.g., 'k' for kilo)"
                        },
                        "unit_time": {
                            "type": "string",
                            "description": "[INTEGRATION ONLY] Time unit for integration (e.g., 'h' for hours)"
                        },
                        "round": {
                            "type": "integer",
                            "description": "[INTEGRATION ONLY] Number of decimals to round the result (default: 2)"
                        },
                        "cycle": {
                            "type": "string",
                            "enum": ["quarter-hourly", "hourly", "daily", "weekly", "monthly", "bimonthly", "quarterly", "yearly"],
                            "description": "[UTILITY_METER ONLY] Reset cycle: quarter-hourly, hourly, daily, weekly, monthly, bimonthly, quarterly, or yearly"
                        },
                        "offset": {
                            "type": "integer",
                            "description": "[UTILITY_METER ONLY] Day offset for cycle reset (0-28)"
                        },
                        "net_consumption": {
                            "type": "boolean",
                            "description": "[UTILITY_METER ONLY] Enable net consumption mode (default: false)"
                        },
                        "min_gradient": {
                            "type": "number",
                            "description": "[TREND ONLY] Minimum gradient to trigger trend detection"
                        },
                        "max_samples": {
                            "type": "integer",
                            "description": "[TREND ONLY] Maximum number of samples for trend calculation"
                        },
                        "sample_duration": {
                            "type": "number",
                            "description": "[TREND ONLY] Sample duration in seconds"
                        },
                        "filter": {
                            "type": "string",
                            "enum": ["lowpass", "outlier", "range", "time_simple_moving_average", "time_throttle", "throttle"],
                            "description": "[FILTER ONLY - REQUIRED] Filter algorithm: lowpass (smoothing), outlier (remove spikes), range (clamp values), time_simple_moving_average, time_throttle, or throttle"
                        },
                        "filter_precision": {
                            "type": "integer",
                            "description": "[FILTER ONLY] Number of decimal places for filter output (default: 2)"
                        },
                        "filter_radius": {
                            "type": "number",
                            "description": "[FILTER - outlier/range] Radius for outlier detection or range clamping"
                        },
                        "filter_window_size": {
                            "type": "integer",
                            "description": "[FILTER - lowpass/time_simple_moving_average] Window size for averaging (default: 1)"
                        },
                        "filter_time_constant": {
                            "type": "integer",
                            "description": "[FILTER - lowpass] Time constant in seconds for low-pass filter"
                        },
                        "entities": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "[GROUP ONLY - REQUIRED] List of entity_ids to group together (e.g., ['light.living_room', 'light.bedroom'])"
                        },
                        "all": {
                            "type": "boolean",
                            "description": "[GROUP ONLY] Require all entities to be 'on' for group to be 'on' (default: false, any entity 'on' makes group 'on')"
                        },
                        "state": {
                            "type": "string",
                            "description": "[template_* ONLY] Jinja2 template for the entity state. Required for most template types except template_button. Examples: '{{ states(\"sensor.temp\") | float }}', '{{ is_state(\"binary_sensor.door\", \"on\") }}'"
                        },
                        "device_class": {
                            "type": "string",
                            "description": "[template_*/THRESHOLD/TOD/TREND ONLY] Device class (e.g., 'temperature', 'humidity', 'motion', 'door'). See Home Assistant docs for valid classes per domain."
                        },
                        "state_class": {
                            "type": "string",
                            "enum": ["measurement", "total", "total_increasing"],
                            "description": "[template_sensor ONLY] State class for long-term statistics tracking."
                        },
                        "unit_of_measurement": {
                            "type": "string",
                            "description": "[template_sensor/DERIVATIVE/MIN_MAX/STATISTICS/INTEGRATION ONLY] Unit of measurement (e.g., '°C', '%', 'W', 'kWh')"
                        },
                        "turn_on": {
                            "type": "object",
                            "description": "[template_switch/template_light/template_fan ONLY] Action to execute when turning on. Object with 'service', 'target', and optional 'data'. Example: {\"service\": \"light.turn_on\", \"target\": {\"entity_id\": \"light.living\"}}",
                            "additionalProperties": True
                        },
                        "turn_off": {
                            "type": "object",
                            "description": "[template_switch/template_light/template_fan ONLY] Action to execute when turning off. Same format as turn_on.",
                            "additionalProperties": True
                        },
                        "set_value": {
                            "type": "object",
                            "description": "[template_number ONLY] Action to execute when setting value. Use '{{ value }}' in the action to reference the set value.",
                            "additionalProperties": True
                        },
                        "press": {
                            "type": "object",
                            "description": "[template_button ONLY] Action to execute when button is pressed.",
                            "additionalProperties": True
                        },
                        "select_option": {
                            "type": "object",
                            "description": "[template_select ONLY] Action to execute when selecting an option. Use '{{ option }}' to reference the selected option.",
                            "additionalProperties": True
                        },
                        "open_cover": {
                            "type": "object",
                            "description": "[template_cover ONLY] Action to open the cover.",
                            "additionalProperties": True
                        },
                        "close_cover": {
                            "type": "object",
                            "description": "[template_cover ONLY] Action to close the cover.",
                            "additionalProperties": True
                        },
                        "stop_cover": {
                            "type": "object",
                            "description": "[template_cover ONLY] Action to stop the cover.",
                            "additionalProperties": True
                        },
                        "lock": {
                            "type": "object",
                            "description": "[template_lock ONLY] Action to lock.",
                            "additionalProperties": True
                        },
                        "unlock": {
                            "type": "object",
                            "description": "[template_lock ONLY] Action to unlock.",
                            "additionalProperties": True
                        },
                        "start": {
                            "type": "object",
                            "description": "[template_vacuum ONLY] Action to start cleaning.",
                            "additionalProperties": True
                        },
                        "url": {
                            "type": "string",
                            "description": "[template_image ONLY] Jinja2 template for the image URL."
                        },
                        "verify_ssl": {
                            "type": "boolean",
                            "description": "[template_image ONLY] Verify SSL certificate (default: true)."
                        },
                        "condition": {
                            "type": "string",
                            "description": "[template_weather ONLY] Jinja2 template for weather condition."
                        },
                        "temperature": {
                            "type": "string",
                            "description": "[template_weather ONLY] Jinja2 template for temperature."
                        },
                        "humidity": {
                            "type": "string",
                            "description": "[template_weather ONLY] Jinja2 template for humidity."
                        },
                        "event_type": {
                            "type": "string",
                            "description": "[template_event ONLY] Jinja2 template for event type."
                        },
                        "availability": {
                            "type": "string",
                            "description": "[template_* ONLY] Jinja2 template for entity availability (returns true/false)."
                        },
                        "attributes": {
                            "type": "object",
                            "description": "[template_* ONLY] Additional attributes as Jinja2 templates (e.g., {'friendly_name': '{{ ... }}', 'custom_attr': '{{ ... }}'})"
                        },
                        "target_domain": {
                            "type": "string",
                            "enum": ["light", "cover", "fan", "lock", "siren", "valve"],
                            "description": "[SWITCH_AS_X ONLY - REQUIRED] Domain to convert the switch to (e.g., 'light' to make switch appear as a light, 'fan' for fan, 'cover' for cover)"
                        },
                        "heater": {
                            "type": "string",
                            "description": "[GENERIC_THERMOSTAT ONLY - REQUIRED] Switch entity_id that controls the heater (e.g., 'switch.heater')"
                        },
                        "target_sensor": {
                            "type": "string",
                            "description": "[GENERIC_THERMOSTAT/GENERIC_HYGROSTAT ONLY - REQUIRED] Sensor entity_id for measuring current temperature or humidity (e.g., 'sensor.living_room_temp' or 'sensor.humidity')"
                        },
                        "humidifier": {
                            "type": "string",
                            "description": "[GENERIC_HYGROSTAT ONLY - REQUIRED] Switch entity_id that controls the humidifier/dehumidifier (e.g., 'switch.dehumidifier')"
                        },
                        "device_class": {
                            "type": "string",
                            "enum": ["humidifier", "dehumidifier"],
                            "description": "[GENERIC_HYGROSTAT ONLY] Device class - 'humidifier' (adds moisture, default) or 'dehumidifier' (removes moisture)"
                        },
                        "min_temp": {
                            "type": "number",
                            "description": "[GENERIC_THERMOSTAT ONLY] Minimum set point temperature (e.g., 10)"
                        },
                        "max_temp": {
                            "type": "number",
                            "description": "[GENERIC_THERMOSTAT ONLY] Maximum set point temperature (e.g., 30)"
                        },
                        "target_temp": {
                            "type": "number",
                            "description": "[GENERIC_THERMOSTAT ONLY] Initial target temperature (e.g., 20)"
                        },
                        "ac_mode": {
                            "type": "boolean",
                            "description": "[GENERIC_THERMOSTAT ONLY] Treat heater switch as cooling device (AC mode). Default: false"
                        },
                        "initial_hvac_mode": {
                            "type": "string",
                            "enum": ["off", "heat", "cool"],
                            "description": "[GENERIC_THERMOSTAT ONLY] Initial HVAC mode: 'off', 'heat', or 'cool'"
                        },
                        "min_humidity": {
                            "type": "number",
                            "description": "[GENERIC_HYGROSTAT ONLY] Minimum set point humidity percentage (0-100)"
                        },
                        "max_humidity": {
                            "type": "number",
                            "description": "[GENERIC_HYGROSTAT ONLY] Maximum set point humidity percentage (0-100)"
                        },
                        "target_humidity": {
                            "type": "number",
                            "description": "[GENERIC_HYGROSTAT ONLY] Initial target humidity percentage (0-100)"
                        }
                    },
                    "required": ["helper_type", "name"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "list_helpers",
                "description": "List all helper entities or filter by type. Returns storage-backed helpers, config flow helpers, and template helpers. Use this to discover existing helpers before creating new ones.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "helper_type": {
                            "type": "string",
                            "enum": [
                                "input_button", "input_boolean", "input_number", "input_text",
                                "input_select", "input_datetime", "timer", "counter", "schedule",
                                "utility_meter", "derivative", "integration", "statistics",
                                "min_max", "threshold", "trend", "filter",
                                "tod", "generic_thermostat", "generic_hygrostat",
                                "group_binary_sensor", "group_cover", "group_fan", "group_light",
                                "group_lock", "group_media_player", "group_switch",
                                "switch_as_x_cover", "switch_as_x_fan", "switch_as_x_light",
                                "switch_as_x_lock", "switch_as_x_siren", "switch_as_x_valve",
                                "random_sensor", "random_binary_sensor",
                                "template_sensor", "template_binary_sensor", "template_switch",
                                "template_light", "template_cover", "template_fan", "template_lock",
                                "template_button", "template_number", "template_select",
                                "template_alarm_control_panel", "template_image", "template_event",
                                "template_update", "template_vacuum", "template_weather"
                            ],
                            "description": "Filter by specific helper type (optional - omit to list all helpers)"
                        },
                        "query": {
                            "type": "string",
                            "description": "Search query to filter helpers by name or ID (optional)"
                        }
                    },
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "get_helper_details",
                "description": "Get detailed information about a specific helper including its current state, configuration, and attributes. Works with both storage-backed helpers (entity_id) and template helpers (entry_id from list_helpers).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "entity_id": {
                            "type": "string",
                            "description": "The helper identifier: entity_id for storage helpers (e.g., 'input_boolean.vacation_mode') OR entry_id for template helpers (26-char ULID string from list_helpers)"
                        }
                    },
                    "required": ["entity_id"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "update_helper",
                "description": "Update an existing helper's configuration (name, icon, min/max values, options, state template, etc.). Works with both storage-backed helpers (entity_id) and template helpers (entry_id from list_helpers). To change a helper's current STATE/VALUE, use control_helper instead.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "entity_id": {
                            "type": "string",
                            "description": "The helper identifier: entity_id for storage helpers (e.g., 'input_boolean.vacation_mode') OR entry_id for template helpers (26-char ULID string from list_helpers)"
                        },
                        "name": {
                            "type": "string",
                            "description": "New friendly name"
                        },
                        "icon": {
                            "type": "string",
                            "description": "New icon (e.g., 'mdi:home')"
                        },
                        "min": {
                            "type": "number",
                            "description": "[input_number only] New minimum value"
                        },
                        "max": {
                            "type": "number",
                            "description": "[input_number only] New maximum value"
                        },
                        "step": {
                            "type": "number",
                            "description": "[input_number only] New step increment"
                        },
                        "options": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "[input_select only] New list of options"
                        },
                        "state": {
                            "type": "string",
                            "description": "[template_* only] New Jinja2 template for the entity state"
                        },
                        "unit_of_measurement": {
                            "type": "string",
                            "description": "[template_sensor only] New unit of measurement"
                        },
                        "device_class": {
                            "type": "string",
                            "description": "[template_* only] New device class"
                        }
                    },
                    "required": ["entity_id"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "delete_helper",
                "description": "Permanently delete a helper entity. Works with both storage-backed helpers (entity_id) and template helpers (entry_id). This action cannot be undone.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "entity_id": {
                            "type": "string",
                            "description": "The helper identifier to delete: entity_id for storage helpers (e.g., 'input_boolean.old_helper') OR entry_id for template helpers (26-char ULID string from list_helpers)"
                        }
                    },
                    "required": ["entity_id"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "control_helper",
                "description": """Control a helper entity by changing its state or value. This is for runtime control, not configuration changes.

ACTIONS BY HELPER TYPE:
- input_button: 'press'
- input_boolean: 'turn_on', 'turn_off', 'toggle'
- input_number: 'set_value' (requires value), 'increment', 'decrement'
- input_text: 'set_value' (requires value as string)
- input_select: 'select_option' (requires value from options list), 'select_next', 'select_previous'
- input_datetime: 'set_datetime' (requires value in appropriate format)
- timer: 'start', 'pause', 'cancel', 'finish'
- counter: 'increment', 'decrement', 'reset', 'set_value' (requires value)
- schedule: NO control actions (state-based helper, not controllable)

EXAMPLES:
- Turn on boolean: control_helper('input_boolean.vacation_mode', 'turn_on')
- Set number: control_helper('input_number.temp_threshold', 'set_value', value=20.5)
- Select option: control_helper('input_select.house_mode', 'select_option', value='Away')
- Start timer: control_helper('timer.cooking_timer', 'start')
- Increment counter: control_helper('counter.door_opens', 'increment')""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "entity_id": {
                            "type": "string",
                            "description": "The helper entity ID to control"
                        },
                        "action": {
                            "type": "string",
                            "description": "Action to perform (see description for available actions per type)"
                        },
                        "value": {
                            "description": "Value to set (required for set_value, select_option, set_datetime actions). Type depends on helper type."
                        }
                    },
                    "required": ["entity_id", "action"]
                }
            }
        }
    ]


def get_automation_tool_schemas():
    """Returns the automation discovery and management tools"""
    return [
        {
            "type": "function",
            "function": {
                "name": "list_services",
                "description": """List available Home Assistant services for a domain.

Use this to discover what actions/services can be called. Helpful for:
- Understanding what services exist for automation actions
- Finding the correct service name and required parameters
- Discovering domain-specific capabilities

EXAMPLES:
- list_services(domain="light") → turn_on, turn_off, toggle, etc.
- list_services(domain="automation") → trigger, turn_on, turn_off, toggle, reload
- list_services(domain="notify") → mobile_app_xxx, persistent_notification, etc.
- list_services() → All domains with their service names (use to find available domains)

Common domains: light, switch, automation, script, scene, climate, cover, fan,
media_player, notify, input_boolean, input_number, input_select""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "domain": {
                            "type": "string",
                            "description": "Filter by domain (e.g., 'light', 'switch', 'automation', 'notify'). If omitted, returns all domains with service names."
                        }
                    },
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "render_template",
                "description": """Render a Jinja2 template to see its output.

Use this to TEST templates before using them in automations or scripts.
Templates can access entity states, attributes, and Home Assistant functions.

COMMON TEMPLATE FUNCTIONS:
- states('entity_id') → Get state value (e.g., "on", "off", "21.5")
- state_attr('entity_id', 'attribute') → Get specific attribute
- is_state('entity_id', 'value') → Check if state matches (returns True/False)
- is_state_attr('entity_id', 'attr', 'value') → Check attribute value
- now() → Current local datetime
- utcnow() → Current UTC datetime
- as_timestamp(value) → Convert to Unix timestamp
- states.domain → All entities in a domain (e.g., states.light)

TEMPLATE EXAMPLES:
- "{{ states('sensor.temperature') }}" → "21.5"
- "{{ state_attr('light.living_room', 'brightness') }}" → "255"
- "{{ is_state('binary_sensor.door', 'on') }}" → "True"
- "{{ states('sun.sun') }}" → "above_horizon" or "below_horizon"
- "{{ states.light | selectattr('state', 'eq', 'on') | list | count }}" → "3" (count lights on)
- "{{ now().hour }}" → "14" (current hour)
- "{{ (states('sensor.temp') | float) > 25 }}" → "True" (comparison)

NOTE: Template must contain {{ }} for expressions or {% %} for statements.""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "template": {
                            "type": "string",
                            "description": "Jinja2 template string to render. Must use {{ }} for expressions or {% %} for control statements."
                        }
                    },
                    "required": ["template"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "list_automations",
                "description": """List all automations in Home Assistant.

Returns automation entities with their:
- entity_id (automation.xxx)
- alias (friendly name)
- state (on/off - whether automation is enabled)
- last_triggered timestamp
- mode (single, restart, queued, parallel)

Use this to:
- Discover existing automations before creating or modifying
- Find automation IDs for get_automation_details or control_automation
- Check which automations are enabled/disabled

EXAMPLES:
- list_automations() → All automations
- list_automations(query="motion") → Automations with "motion" in name
- list_automations(query="light") → Automations related to lights""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Optional search query to filter by automation name/alias (case-insensitive)"
                        }
                    },
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "get_automation_details",
                "description": """Get the full YAML configuration of an automation.

Returns the complete automation config including:
- id, alias, description
- trigger(s) with all parameters
- condition(s) if any
- action(s) with service calls
- mode (single, restart, queued, parallel)

Use this to:
- Understand how an existing automation works
- Before modifying an automation (to see current structure)
- Debug or troubleshoot automation issues
- Learn automation patterns from existing examples

EXAMPLES:
- get_automation_details("motion_lights") → Config for automation.motion_lights
- get_automation_details("automation.morning_routine") → Also accepts full entity_id""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "automation_id": {
                            "type": "string",
                            "description": "Automation ID (e.g., 'motion_lights') or full entity_id (e.g., 'automation.motion_lights')"
                        }
                    },
                    "required": ["automation_id"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "create_automation",
                "description": """Create a new automation.

IMPORTANT WORKFLOW:
1. ALWAYS search_entities FIRST to get correct entity_ids
2. If not found, ALSO call list_helpers() - input_boolean can act as switches
3. Use the exact entity_id from search results

CRITICAL JSON RULES:
- trigger[] and action[] MUST be arrays of OBJECTS only
- NEVER include strings in trigger[] or action[]
- Pass mode, description as separate parameters, NOT inside action[]

EXAMPLES:

1. Simple motion light:
   create_automation(
       alias="Motion Light",
       trigger=[{"platform": "state", "entity_id": "binary_sensor.motion", "to": "on"}],
       action=[{"service": "light.turn_on", "target": {"entity_id": "light.room"}}],
       mode="single"
   )

2. ON/OFF in ONE automation (use choose block):
   create_automation(
       alias="Motion Light Auto",
       trigger=[
           {"platform": "state", "entity_id": "binary_sensor.motion", "to": "on", "id": "motion_on"},
           {"platform": "state", "entity_id": "binary_sensor.motion", "to": "off", "id": "motion_off"}
       ],
       action=[{
           "choose": [
               {"conditions": [{"condition": "trigger", "id": "motion_on"}],
                "sequence": [{"service": "light.turn_on", "target": {"entity_id": "light.room"}}]},
               {"conditions": [{"condition": "trigger", "id": "motion_off"}],
                "sequence": [{"service": "light.turn_off", "target": {"entity_id": "light.room"}}]}
           ]
       }],
       mode="single"
   )

WRONG - DO NOT DO THIS:
action=[{"choose": [...]}, "mode", "single"]

The action[] array must ONLY contain objects, never strings!
""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "alias": {
                            "type": "string",
                            "description": "Friendly name of the automation"
                        },
                        "description": {
                            "type": "string",
                            "description": "Optional description of what the automation does"
                        },
                        "mode": {
                            "type": "string",
                            "enum": ["single", "restart", "queued", "parallel"],
                            "description": "Execution mode (default: single)",
                            "default": "single"
                        },
                        "trigger": {
                            "type": "array",
                            "items": {"type": "object"},
                            "description": "List of trigger configurations"
                        },
                        "condition": {
                            "type": "array",
                            "items": {"type": "object"},
                            "description": "List of condition configurations (optional)"
                        },
                        "action": {
                            "type": "array",
                            "items": {"type": "object"},
                            "description": "List of action configurations"
                        }
                    },
                    "required": ["alias", "trigger", "action"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "update_automation",
                "description": """Update an existing automation's configuration (alias, triggers, actions, etc.).

IMPORTANT: Always call get_automation_details FIRST to see current config before updating!

When updating, you must provide the complete trigger/action arrays (they replace the existing ones).
If multiple triggers need different actions, use 'choose' blocks with trigger IDs (see create_automation).

WORKFLOW:
1. get_automation_details(automation_id) - see current config
2. Modify the config as needed
3. update_automation(automation_id, trigger=[...], action=[...])
""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "automation_id": {
                            "type": "string",
                            "description": "The automation ID (or entity_id) to update"
                        },
                        "alias": {
                            "type": "string",
                            "description": "New friendly name"
                        },
                        "description": {
                            "type": "string",
                            "description": "New description"
                        },
                        "mode": {
                            "type": "string",
                            "enum": ["single", "restart", "queued", "parallel"]
                        },
                        "trigger": {
                            "type": "array",
                            "items": {"type": "object"}
                        },
                        "condition": {
                            "type": "array",
                            "items": {"type": "object"}
                        },
                        "action": {
                            "type": "array",
                            "items": {"type": "object"}
                        }
                    },
                    "required": ["automation_id"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "delete_automation",
                "description": "Delete an existing automation.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "automation_id": {
                            "type": "string",
                            "description": "The automation ID (or entity_id) to delete"
                        }
                    },
                    "required": ["automation_id"]
                }
            }
        }
    ]


def get_dashboard_tool_schemas():
    """Returns the 11 dashboard management tools"""
    return [
        # ==================== Dashboard Operations ====================
        {
            "type": "function",
            "function": {
                "name": "list_dashboards",
                "description": """List all Lovelace dashboards in Home Assistant.

Returns dashboard metadata including:
- id: Dashboard identifier
- url_path: URL path (e.g., 'my-dashboard')
- title: Sidebar display name
- icon: MDI icon
- require_admin: Whether admin access is required
- show_in_sidebar: Whether visible in sidebar

Use this to discover existing dashboards before creating or modifying.

EXAMPLES:
- list_dashboards() -> All dashboards with metadata""",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "get_dashboard_config",
                "description": """Get the full configuration of a Lovelace dashboard.

Returns the complete dashboard structure including:
- title: Dashboard title
- views[]: Array of views (tabs)
  - Each view contains: title, path, icon, cards[]
- Card configurations with their types and entity references

IMPORTANT:
- url_path is optional. If omitted, returns the default 'lovelace' dashboard
- Use this BEFORE modifying views or cards to understand current structure
- View and card indices are 0-based

EXAMPLES:
- get_dashboard_config() -> Default dashboard config
- get_dashboard_config(url_path="my-dashboard") -> Custom dashboard config""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url_path": {
                            "type": "string",
                            "description": "Dashboard URL path (omit for default 'lovelace' dashboard)"
                        }
                    },
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "create_dashboard",
                "description": """Create a new Lovelace dashboard.

Creates an empty dashboard that can then have views and cards added.

IMPORTANT URL PATH RULES:
- url_path MUST contain a hyphen (e.g., 'my-dashboard', 'admin-panel')
- Single-word paths like 'dashboard' will be rejected
- Use lowercase letters, numbers, and hyphens only

EXAMPLES:
- create_dashboard(url_path="tablet-view", title="Tablet Dashboard", icon="mdi:tablet")
- create_dashboard(url_path="admin-panel", title="Admin Panel", require_admin=True)
- create_dashboard(url_path="hidden-dash", title="Hidden", show_in_sidebar=False)""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url_path": {
                            "type": "string",
                            "description": "URL path for the dashboard (MUST contain hyphen, e.g., 'my-dashboard')"
                        },
                        "title": {
                            "type": "string",
                            "description": "Title displayed in sidebar"
                        },
                        "icon": {
                            "type": "string",
                            "description": "MDI icon (e.g., 'mdi:view-dashboard', 'mdi:tablet')"
                        },
                        "require_admin": {
                            "type": "boolean",
                            "description": "Require admin access (default: false)"
                        },
                        "show_in_sidebar": {
                            "type": "boolean",
                            "description": "Show in sidebar navigation (default: true)"
                        }
                    },
                    "required": ["url_path", "title"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "update_dashboard",
                "description": """Update a dashboard's metadata (title, icon, visibility).

Note: This updates the dashboard properties, NOT its views/cards content.
To modify views or cards, use update_view or update_card.

EXAMPLES:
- update_dashboard(dashboard_id="my-dashboard", title="New Title")
- update_dashboard(dashboard_id="admin-panel", icon="mdi:shield", require_admin=True)""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "dashboard_id": {
                            "type": "string",
                            "description": "Dashboard ID (same as url_path)"
                        },
                        "title": {
                            "type": "string",
                            "description": "New title"
                        },
                        "icon": {
                            "type": "string",
                            "description": "New MDI icon"
                        },
                        "require_admin": {
                            "type": "boolean",
                            "description": "Require admin access"
                        },
                        "show_in_sidebar": {
                            "type": "boolean",
                            "description": "Show in sidebar"
                        }
                    },
                    "required": ["dashboard_id"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "delete_dashboard",
                "description": """Delete a Lovelace dashboard.

WARNING: This permanently removes the dashboard and all its views/cards.
Cannot delete the default 'lovelace' dashboard.

EXAMPLES:
- delete_dashboard(dashboard_id="old-dashboard")""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "dashboard_id": {
                            "type": "string",
                            "description": "Dashboard ID to delete"
                        }
                    },
                    "required": ["dashboard_id"]
                }
            }
        },
        # ==================== View Operations ====================
        {
            "type": "function",
            "function": {
                "name": "create_view",
                "description": """Add a view (tab) to a dashboard.

Views are the tabs you see at the top of a dashboard.
Each view contains cards arranged in a layout.

WORKFLOW:
1. Call get_dashboard_config() first to see existing views
2. Create the view with initial cards or empty

EXAMPLES:
- create_view(title="Living Room") -> Add to default dashboard
- create_view(url_path="my-dashboard", title="Lights", icon="mdi:lightbulb", path="lights")
- create_view(title="Overview", cards=[{"type": "entities", "entities": ["light.living_room"]}])""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url_path": {
                            "type": "string",
                            "description": "Dashboard URL path (omit for default dashboard)"
                        },
                        "title": {
                            "type": "string",
                            "description": "View title (shown in tab)"
                        },
                        "path": {
                            "type": "string",
                            "description": "URL path segment for this view (e.g., 'lights' for /lovelace/lights)"
                        },
                        "icon": {
                            "type": "string",
                            "description": "MDI icon for the tab"
                        },
                        "cards": {
                            "type": "array",
                            "items": {"type": "object"},
                            "description": "Initial cards for this view (optional)"
                        },
                        "position": {
                            "type": "integer",
                            "description": "Position in view list (0-indexed, omit to add at end)"
                        }
                    },
                    "required": ["title"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "update_view",
                "description": """Update a view's properties (title, icon, path).

Note: To modify cards within a view, use create_card/update_card/delete_card.
Get current config first with get_dashboard_config() to find view_index.

EXAMPLES:
- update_view(view_index=0, title="New Title")
- update_view(url_path="my-dashboard", view_index=1, icon="mdi:sofa")""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url_path": {
                            "type": "string",
                            "description": "Dashboard URL path (omit for default)"
                        },
                        "view_index": {
                            "type": "integer",
                            "description": "View index (0-based, first view is 0)"
                        },
                        "title": {
                            "type": "string",
                            "description": "New view title"
                        },
                        "path": {
                            "type": "string",
                            "description": "New URL path segment"
                        },
                        "icon": {
                            "type": "string",
                            "description": "New MDI icon"
                        }
                    },
                    "required": ["view_index"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "delete_view",
                "description": """Remove a view from a dashboard.

WARNING: This deletes the view and ALL its cards permanently.
Use get_dashboard_config() first to confirm the correct view_index.

EXAMPLES:
- delete_view(view_index=2) -> Delete 3rd view from default dashboard
- delete_view(url_path="my-dashboard", view_index=0) -> Delete first view""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url_path": {
                            "type": "string",
                            "description": "Dashboard URL path (omit for default)"
                        },
                        "view_index": {
                            "type": "integer",
                            "description": "View index to delete (0-based)"
                        }
                    },
                    "required": ["view_index"]
                }
            }
        },
        # ==================== Card Operations ====================
        {
            "type": "function",
            "function": {
                "name": "create_card",
                "description": """Add a card to a view.

IMPORTANT: Always search_entities FIRST to get correct entity_ids!

COMMON CARD TYPES:
- entities: List of entity rows (most versatile)
- button: Single entity button with tap action
- gauge: Circular gauge for sensors
- history-graph: Historical data chart
- light: Light control with brightness
- thermostat: Climate control
- weather-forecast: Weather display
- tile: Modern tile card (HA 2023+)
- markdown: Custom text/markdown
- horizontal-stack/vertical-stack: Container for multiple cards
- grid: Grid layout container
- area: Area-based card showing all entities

CARD CONFIG EXAMPLES:

1. Entities card (list multiple entities):
   {"type": "entities", "title": "Living Room", "entities": ["light.living_room", "switch.tv", "sensor.temperature"]}

2. Button card (single entity with action):
   {"type": "button", "entity": "light.bedroom", "name": "Bedroom Light", "icon": "mdi:lightbulb"}

3. Gauge card (sensor value):
   {"type": "gauge", "entity": "sensor.temperature", "name": "Temperature", "min": 0, "max": 40}

4. Light card (with brightness slider):
   {"type": "light", "entity": "light.living_room"}

5. History graph:
   {"type": "history-graph", "entities": ["sensor.temperature", "sensor.humidity"], "hours_to_show": 24}

6. Tile card (modern, HA 2023+):
   {"type": "tile", "entity": "light.living_room", "features": [{"type": "light-brightness"}]}

WORKFLOW:
1. search_entities() to find correct entity_ids
2. get_dashboard_config() to find view_index
3. create_card() with proper card_config""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url_path": {
                            "type": "string",
                            "description": "Dashboard URL path (omit for default)"
                        },
                        "view_index": {
                            "type": "integer",
                            "description": "View index to add card to (0-based)"
                        },
                        "card_config": {
                            "type": "object",
                            "description": "Card configuration object. MUST include 'type' field.",
                            "additionalProperties": True
                        },
                        "position": {
                            "type": "integer",
                            "description": "Position in cards list (omit to add at end)"
                        }
                    },
                    "required": ["view_index", "card_config"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "update_card",
                "description": """Update a card's configuration.

IMPORTANT: You must provide the COMPLETE card_config, not just changed fields.
The entire card configuration is replaced.

WORKFLOW:
1. get_dashboard_config() to see current card config
2. Modify the config as needed
3. update_card() with the full new config

EXAMPLES:
- update_card(view_index=0, card_index=2, card_config={"type": "entities", "title": "New Title", "entities": [...]})""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url_path": {
                            "type": "string",
                            "description": "Dashboard URL path (omit for default)"
                        },
                        "view_index": {
                            "type": "integer",
                            "description": "View index (0-based)"
                        },
                        "card_index": {
                            "type": "integer",
                            "description": "Card index within the view (0-based)"
                        },
                        "card_config": {
                            "type": "object",
                            "description": "Complete new card configuration",
                            "additionalProperties": True
                        }
                    },
                    "required": ["view_index", "card_index", "card_config"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "delete_card",
                "description": """Remove a card from a view.

Use get_dashboard_config() first to find the correct card_index.
Card indices shift when cards are deleted - always re-check indices.

EXAMPLES:
- delete_card(view_index=0, card_index=3) -> Delete 4th card from first view""",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url_path": {
                            "type": "string",
                            "description": "Dashboard URL path (omit for default)"
                        },
                        "view_index": {
                            "type": "integer",
                            "description": "View index (0-based)"
                        },
                        "card_index": {
                            "type": "integer",
                            "description": "Card index to delete (0-based)"
                        }
                    },
                    "required": ["view_index", "card_index"]
                }
            }
        }
    ]


def get_all_tool_schemas():
    """Returns all tool schemas (entities + helpers + automations + dashboards)"""
    return (get_entity_tool_schemas() +
            get_helper_tool_schemas() +
            get_automation_tool_schemas() +
            get_dashboard_tool_schemas())
