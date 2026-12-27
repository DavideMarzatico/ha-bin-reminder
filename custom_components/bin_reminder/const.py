"""Constants for Bin Reminder."""
from __future__ import annotations

DOMAIN = "bin_reminder"

CONF_NOTIFY = "notify_service"
CONF_EVENING_TIME = "evening_time"
CONF_WASTE_TYPES = "waste_types"
CONF_BIN_TYPES = "bin_types"
CONF_PRESENCE = "presence_entity"
CONF_HOME_STATES = "home_states"
CONF_PICKUP_TIME = "pickup_time"
CONF_CHECK_INTERVAL = "check_interval"

DEFAULT_NAME = "Bin Reminder"
DEFAULT_EVENING_TIME = "20:00:00"
DEFAULT_TRACKING_TIME = "09:00:00"
DEFAULT_FIXED_TIME = "17:00:00"
DEFAULT_CHECK_INTERVAL = 15
DEFAULT_HOME_STATES = "home, on"

# Index = datetime.weekday() (Monday = 0). Each key holds the list of waste
# types collected that day.
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]

EVENT_ACTION = "mobile_app_notification_action"
ACTION_PREFIX = "BINREM_"
