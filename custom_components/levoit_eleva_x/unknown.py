# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Read-only adapter for Levoit purifiers this integration does not support yet.

Admission needs a list item that looks like a purifier and a valid read-only status.
No command is ever sent: the device only reads getPurifierStatus with empty data.
"""

import logging

from pyvesync.base_devices.purifier_base import PurifierState
from pyvesync.const import ConnectionStatus, DeviceStatus
from pyvesync.device_map import PurifierMap
from pyvesync.devices.vesyncpurifier import VeSyncAirBaseV2
from pyvesync.utils.errors import VeSyncAPIResponseError
from pyvesync.utils.helpers import Helpers

from .mapped import MAPPING_WRITE, MappedWrites
from .support_privacy import sanitize

_LOGGER = logging.getLogger(__name__)

# Local only: never registered in pyvesync's global device maps.
UNKNOWN_MAP = PurifierMap(
    class_name="VeSyncAirBaseV2",
    dev_types=[],
    device_alias="Levoit purifier (not yet supported)",  # required since pyvesync 3.5
    model_name="Levoit purifier (not yet supported)",
    model_display="Levoit purifier (not yet supported)",
    setup_entry="unknown",
    modes=[],
    fan_levels=[],
    features=[],
)

MEASUREMENTS = ("PM1", "PM25", "PM10", "AQI")
FILTERS = ("filterLifePercent", "carbonFilterLifePercent")


def is_unknown_candidate(item: dict, supported: frozenset[str]) -> bool:
    """`deviceType` starts with LAP- or `configModule` contains _APR_, and is not supported."""
    device_type = item.get("deviceType")
    config_module = item.get("configModule")
    if not isinstance(device_type, str) or device_type in supported:
        return False
    return device_type.startswith("LAP-") or (
        isinstance(config_module, str) and "_APR_" in config_module
    )


def safe_model(device) -> str:
    """Model as shown in issues and reports: redacted when the cloud value looks private."""
    return sanitize(device.device_type, key="deviceType")


def safe_config_module(device) -> str:
    return sanitize(device.config_module, key="configModule")


def _int_in(value, low, high=None):
    return type(value) is int and value >= low and (high is None or value <= high)


def _code(container):
    code = container.get("code") if isinstance(container, dict) else None
    return code if type(code) is int else None


def _zero_code(container):
    return _code(container) == 0


def parse_unknown_state(result: dict) -> dict | None:
    """Keep only recognized, valid fields; None unless powerSwitch is an int 0 or 1."""
    if not isinstance(result, dict):
        return None
    power = result.get("powerSwitch")
    if type(power) is not int or power not in (0, 1):
        return None
    parsed = {"powerSwitch": power}
    for field in MEASUREMENTS:
        value = result.get(field)
        parsed[field] = value if _int_in(value, 0) and value != 255 else None
    value = result.get("AQLevel")
    parsed["AQLevel"] = value if _int_in(value, 1, 4) else None
    for field in FILTERS:
        value = result.get(field)
        parsed[field] = value if _int_in(value, 0, 100) else None
    return parsed


class UnknownState(PurifierState):
    __slots__ = ("carbon_filter_life", "aqi")

    def __init__(self, device, details):
        super().__init__(device, details, UNKNOWN_MAP)
        # Nothing is known until the first valid read; never trust list defaults.
        self.device_status = DeviceStatus.UNKNOWN
        self.carbon_filter_life = None
        self.aqi = None


class UnknownPurifier(MappedWrites, VeSyncAirBaseV2):
    """No modes, levels or features; state comes only from a validated status read."""

    __slots__ = ("admitted", "raw_status", "raw_list_prop")

    def __init__(self, details, manager):
        super().__init__(details, manager, UNKNOWN_MAP)
        self.state = UnknownState(self, details)
        self.admitted = False
        # Raw cloud fields for mapping: last VALID status result, this cycle's list prop.
        self.raw_status = None
        self.raw_list_prop = None

    async def call_bypassv2_api(self, payload_method, data=None, *args, **kwargs):
        # Read-only except inside a guarded mapping write (MappedWrites): otherwise only
        # the status read leaves.
        if payload_method != "getPurifierStatus" and not MAPPING_WRITE.get():
            raise VeSyncAPIResponseError("Unknown purifiers are read-only")
        return await super().call_bypassv2_api(payload_method, data, *args, **kwargs)

    async def get_details(self):
        # Codes are checked here, not by pyvesync's helper: it logs the device name and
        # warns on every error, and a failing candidate is retried every interval.
        response = await self.call_bypassv2_api("getPurifierStatus", {})
        outer = response.get("result") if isinstance(response, dict) else None
        if not _zero_code(response) or not _zero_code(outer):
            _LOGGER.debug(
                "Unknown purifier %s: status rejected, codes %s/%s",
                safe_model(self),
                _code(response),
                _code(outer),
            )
            raise VeSyncAPIResponseError("Invalid unknown purifier status acknowledgement")
        data = parse_unknown_state(outer.get("result"))
        if data is None:
            _LOGGER.debug("Unknown purifier %s: status without a valid power", safe_model(self))
            raise VeSyncAPIResponseError("Invalid unknown purifier state")
        # What process_dev_response records on success, without its name-bearing log line.
        self.raw_status = outer.get("result")
        self.state.update_ts()
        self.last_response = Helpers.parse_error_code(response)
        self.last_response.response_data = response
        state = self.state
        state.device_status = DeviceStatus.from_int(data["powerSwitch"])
        state.pm1, state.pm25, state.pm10 = data["PM1"], data["PM25"], data["PM10"]
        state.aqi = data["AQI"]
        state.air_quality_level = data["AQLevel"]
        state.filter_life = data["filterLifePercent"]
        state.carbon_filter_life = data["carbonFilterLifePercent"]
        state.connection_status = ConnectionStatus.ONLINE
