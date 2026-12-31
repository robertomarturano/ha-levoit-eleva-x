# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Eleva names over our library (vesync/), and the device-list reader.

The payload functions build for the 300X EU unless another model is given. Its state schema was confirmed
by a read-only report of a real purifier, firmware 1.0.10.
Write payloads follow pyvesync BaseV2 / upstream PR 546; EU hardware tests pending.
Optional accessory fields follow the compatibility evidence in EU PR 548.
"""

# Absolute, because tests also load this file alone, outside its package.
from custom_components.levoit_eleva_x.vesync import commands
from custom_components.levoit_eleva_x.vesync.models import Family, get_model
from custom_components.levoit_eleva_x.vesync.status import (
    ACCESSORY_FIELDS,
    ELEVA_EU,
    parse_eleva_eu,
    parse_list_item,
)

ELEVA_MODEL = ELEVA_EU.device_type
ELEVA_MODES = ELEVA_EU.modes
ELEVA_LEVELS = ELEVA_EU.levels
# Turbo is how the app and the card name manual at the top level.
TURBO = "turbo"
TURBO_LEVEL = 4
OPTIONAL_SWITCH_FIELDS = ACCESSORY_FIELDS
parse_state = parse_eleva_eu
# Not setBuzzer: the audio setting has its own guarded path.
_SWITCH_METHODS = {
    "setSwitch": "power",
    "setDisplay": "display",
    "setChildLock": "child_lock",
    "setLightDetection": "light_detection",
}


class DisplayInterlockError(ValueError):
    """Display requires an explicitly reported, confirmed light-detection off state."""


def is_eleva(device):
    """Whether the device is one of the accepted Eleva types."""
    model = get_model(device.device_type)
    return model is not None and model.family is Family.ELEVA


def display_control_allowed(reported_light_detection, *, pending=False):
    return type(reported_light_detection) is int and reported_light_detection == 0 and not pending


def list_power_states(response):
    """Power only, from list_states; kept for the 0.2.5 contract and its tests."""
    return {key: state["power"] for key, state in list_states(response).items()}


def list_props(response):
    """Raw deviceProp per (cid, subDeviceNo) of every online list item, any model, unvalidated.

    Mapping reads fields the integration does not know; the Eleva-only, validated
    list_states cannot serve it. Offline items and non-dict props are left out.
    """
    if not isinstance(response, dict) or response.get("code") != 0:
        return {}
    result = response.get("result")
    if not isinstance(result, dict) or not isinstance(result.get("list"), list):
        return {}
    props = {}
    for item in result["list"]:
        if not isinstance(item, dict):
            continue
        prop = item.get("deviceProp")
        if not isinstance(prop, dict):
            continue
        if prop.get("connectionStatus", item.get("connectionStatus")) != "online":
            continue
        cid = item.get("cid") or item.get("uuid") or prop.get("wifiMac") or item.get("macID")
        if isinstance(cid, str) and cid:
            props[(cid, item.get("subDeviceNo"))] = prop
    return props


def list_states(response):
    """Read only explicitly supplied, online Eleva device-list states before model defaults.

    pyvesync defaults a missing deviceStatus to off; never use that as evidence.
    Its deserializer also removes deviceProp, so capture the source beforehand.
    The list reflects commands in seconds, getPurifierStatus in minutes.
    """
    if not isinstance(response, dict) or response.get("code") != 0:
        return {}
    result = response.get("result")
    if not isinstance(result, dict) or not isinstance(result.get("list"), list):
        return {}
    states = {}
    for item in result["list"]:
        device_type = item.get("deviceType") if isinstance(item, dict) else None
        model = get_model(device_type) if isinstance(device_type, str) else None
        if model is None or model.family is not Family.ELEVA:
            continue
        prop = item.get("deviceProp")
        prop = prop if isinstance(prop, dict) else {}
        connection = prop.get("connectionStatus", item.get("connectionStatus"))
        if connection != "online":
            continue
        power = prop.get("powerSwitch")
        if power is not None:
            if type(power) is not int or power not in (0, 1):
                continue
            power = "on" if power else "off"
        else:
            power = item.get("deviceStatus")
        if power not in ("on", "off"):
            continue
        cid = item.get("cid") or item.get("uuid") or prop.get("wifiMac") or item.get("macID")
        if isinstance(cid, str) and cid:
            states[(cid, item.get("subDeviceNo"))] = {
                "power": power,
                **parse_list_item(model, prop),
            }
    return states


def switch_payload(method, enabled, model=ELEVA_EU):
    """Explicit bool values; never use bool('off') to determine power state."""
    if type(enabled) is not bool:
        raise ValueError("Explicit boolean required")
    if method not in _SWITCH_METHODS:
        raise ValueError("Unknown Eleva switch command")
    return commands.switch(model, _SWITCH_METHODS[method], enabled)[1]


def speed_payload(level, model=ELEVA_EU):
    try:
        return commands.level(model, level)[1]
    except ValueError:
        raise ValueError("Invalid Eleva speed") from None


def presented_mode(mode, manual_level):
    """The preset shown for a reported mode: manual at level 4 reads as turbo."""
    if mode == "manual" and manual_level == TURBO_LEVEL:
        return TURBO
    return mode


def mode_payload(mode, model=ELEVA_EU):
    try:
        return commands.mode(model, mode)[1]
    except ValueError:
        raise ValueError("Unknown Eleva mode") from None
