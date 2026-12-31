# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Constants for the purifier-only VeSync integration."""

DOMAIN = "levoit_eleva_x"
APP_NAME = "Levoit Eleva X"
DEFAULT_ENTRY_TITLE = "VeSync Cloud"
VERSION = "1.0.0"
CONF_CLIENT_NAME = "client_name"
CONF_CONFIRMATION_TIMEOUT = "confirmation_timeout"
DEFAULT_CONFIRMATION_TIMEOUT = 240
MIN_CONFIRMATION_TIMEOUT = 150
MAX_CONFIRMATION_TIMEOUT = 600
# The device list reflects commands in seconds; read it this often.
LIST_INTERVAL = 30
# Full status of each purifier. Fixed, not an option (quality scale: appropriate-polling).
STATUS_INTERVAL = 120
# A transient cloud error keeps the last good state this long.
CLOUD_ERROR_GRACE = 90
CONF_COUNTRY = "country_code"
# Alexa sends "set the fan to 2" as 20 %.
CONF_ALEXA_SPEED_NUMBERS = "alexa_speed_numbers"
# Ask GitHub once a day whether there is a new release (release_check.py). On at first.
CONF_CHECK_RELEASES = "check_releases"
GITHUB_REPOSITORY = "robertomarturano/ha-levoit-eleva-x"

CONF_SUPPORT_MODE = "support_mode"
CONF_DISCOVERY_MODE = "discovery_mode"
CONF_SUPPORT_DURATION = "support_duration_hours"
CONF_SUPPORT_UNTIL = "support_until"
DEFAULT_SUPPORT_DURATION = 24
# 0.8.0: the switch-off delay is saved in minutes; hours stay only for reading.
CONF_SUPPORT_DURATION_MINUTES = "support_duration_minutes"
DEFAULT_SUPPORT_MINUTES = 60
MIN_SUPPORT_MINUTES = 60
MAX_SUPPORT_MINUTES = 240
MIN_SUPPORT_DURATION = 1
MAX_SUPPORT_DURATION = 168
SUPPORT_INTERVAL = 30
SUPPORT_STORE_VERSION = 1
DISCOVERY_SUFFIXES = ("discovery_change", "discovery_marker")
# Session entities of guided function mapping (0.8.0): they exist on the device page only
# while a mapping session runs. Unique ID "{key}_{suffix}", translation key = suffix.
MAPPING_SESSION_SUFFIXES = (
    "mapping_function",
    "mapping_status",
    "mapping_start",
    "mapping_try",
    "mapping_confirm",
    "mapping_reject",
    "mapping_cancel",
)
MARKER_CHANGES = (
    "unspecified",
    "power",
    "mode",
    "fan_level",
    "auto_profile",
    "display",
    "display_lock",
    "light_detection",
    "audio",
    "timer",
    "other",
)

# Public issue form for mapping reports. The mapping step shows the link only when this is set.
GITHUB_NEW_ISSUE_URL = f"https://github.com/{GITHUB_REPOSITORY}/issues/new?template=mapping.yml"
# The worst case of one function is mapping_session.MAX_FUNCTION_MINUTES.
MAPPING_READS_PER_MINUTE = 4
MAPPING_CUSTOM_NAME_MAX = 60
# hass.data: per entry, the settings written and not yet shown, kept across a reload.
DATA_WRITTEN = f"{DOMAIN}_written_settings"
# hass.data: per entry, the notifications of unconfirmed commands still on view.
DATA_NOTICES = f"{DOMAIN}_unconfirmed_notices"
