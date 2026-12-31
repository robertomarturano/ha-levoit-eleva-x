# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Read the cloud status and the device list: a value is known, or it is None.

A missing or unexpected value is never turned into "off", into a default or into an error.
Two exceptions raise ValueError: a status without a valid power state, and any invalid
control or measurement of the Eleva 300X EU, whose schema is known from a real unit.
In the status of the other families "3", 3.0 and, for a switch, True are numbers, as they were
for pyvesync until 0.8.1; the Eleva types accept integers only.
"""

import re
from copy import deepcopy
from dataclasses import dataclass

from .commands import ANGLES, PET_MODES, PROFILES
from .models import MODELS, Family, Model

ELEVA_EU = MODELS["LAP-C341S-WEU"]
ACCESSORY_FIELDS = (
    "screenState",
    "screenSwitch",
    "childLockSwitch",
    "lightDetectionSwitch",
    "environmentLightState",
)

_SWITCH = (0, 1)
_AIR_LEVELS = range(1, 5)
_PERCENT = range(101)
_DAYS = range(10_001)
_MEASUREMENT = range(1_000_001)
_UNKNOWN_SPEED = 255
_TIMER = range(1439 * 60 + 1)  # seconds; the longest timer the app offers is 23 h 59 min
_SPEEDS = ("manualSpeedLevel", "fanSpeedLevel")
_PARTICLES = ("PM1", "PM25", "PM10")
# Measurements per family. EverestAir and Vital report AQPercent, another scale: not an AQI.
_MEASUREMENTS = {Family.ELEVA: (*_PARTICLES, "AQI"), Family.PET: ("PM25",)}


@dataclass
class Status:
    """What getPurifierStatus says; every None is unknown."""

    power: bool | None = None
    mode: str | None = None  # preset key; "eco" is auto with the eco profile
    level_set: int | None = None
    level_now: int | None = None
    pm1: int | None = None
    pm25: int | None = None
    pm10: int | None = None
    aqi: int | None = None
    air_level: int | None = None  # 1 best, 4 worst
    filter_life: int | None = None
    carbon_filter_life: int | None = None
    pre_filter_life: int | None = None
    filter_remaining_days: int | None = None  # of use, not of the calendar
    child_lock: bool | None = None
    display: bool | None = None  # the setting
    display_now: bool | None = None
    light_detection: bool | None = None  # the setting
    ambient_light: bool | None = None  # as reported: on in a dark room
    mute: bool | None = None
    profile: str | None = None
    room_size: int | None = None
    angle: int | None = None
    timer_remaining: int | None = None  # seconds; the Eleva needs getTimerV2 instead
    quiet_period: str | None = None  # "off", following the "light" or "scheduled"

    @property
    def room_lit(self) -> bool | None:
        """Unknown with light detection off: the purifier then no longer updates the reading."""
        if self.light_detection is not True or self.ambient_light is None:
            return None
        return not self.ambient_light


def parse_status(model: Model, data: dict) -> Status:
    """The inner getPurifierStatus result as typed values."""
    if model.device_type == ELEVA_EU.device_type:
        data = parse_eleva_eu(data)
    elif not isinstance(data, dict):
        raise ValueError("Invalid purifier state")

    def read(value):
        return value if model.family is Family.ELEVA else integer(value)

    def number(field, allowed):
        value = read(data.get(field))
        if allowed is _SWITCH and type(value) is bool and model.family is not Family.ELEVA:
            value = int(value)
        return value if _valid(value, allowed) else None

    if number("powerSwitch", _SWITCH) is None:
        raise ValueError("Invalid purifier power state")

    def switch(field):
        value = number(field, _SWITCH)
        return None if value is None else bool(value)

    air = {field: number(field, _MEASUREMENT) for field in _measurements(model)}
    preference = data.get("autoPreference")
    preference = preference if isinstance(preference, dict) else {}
    profile = preference.get("autoPreferenceType")
    profile = profile if profile in PROFILES else None
    room_size = read(preference.get("roomSize"))
    mode = _work_modes(model).get(_text(data.get("workMode")))
    if mode == "auto" and profile == "eco" and "eco" in model.modes:
        mode = "eco"
    remaining = read(data.get("timerRemain"))
    return Status(
        power=switch("powerSwitch"),
        mode=mode,
        level_set=number("manualSpeedLevel", model.levels),
        level_now=number("fanSpeedLevel", (0, *model.levels)),
        pm1=air.get("PM1"),
        pm25=air.get("PM25"),
        pm10=air.get("PM10"),
        aqi=air.get("AQI"),
        air_level=number("AQLevel", _AIR_LEVELS),
        filter_life=number("filterLifePercent", _PERCENT),
        carbon_filter_life=number("carbonFilterLifePercent", _PERCENT),
        pre_filter_life=number("preFilterLifePercent", _PERCENT),
        filter_remaining_days=number("filterRemainDay", _DAYS),
        child_lock=switch("childLockSwitch"),
        display=switch("screenSwitch"),
        display_now=switch("screenState"),
        light_detection=switch("lightDetectionSwitch"),
        ambient_light=switch("environmentLightState"),
        mute=switch("buzzerSwitch"),
        profile=profile,
        room_size=room_size if type(room_size) is int and room_size >= 0 else None,
        angle=number("fanRotateAngle", ANGLES),
        timer_remaining=remaining if _valid(remaining, _TIMER) else None,
        quiet_period=_quiet_period(data) if "quiet_period" in model.functions else None,
    )


def parse_list_item(model: Model, prop: dict) -> dict:
    """Fast fields of deviceProp, under their cloud names; invalid ones are left out.

    A fan speed of 255 is kept as None: the list does say that the speed is unknown. So is
    any unexpected speed, except on the Eleva 300X EU, where it is left out; and so is an
    unexpected work mode on the other Eleva types.
    """
    allowed = {
        "manualSpeedLevel": model.levels,
        "fanSpeedLevel": (0, *model.levels, _UNKNOWN_SPEED),
        **dict.fromkeys(_measurements(model), _MEASUREMENT),
        "AQLevel": _AIR_LEVELS,
    }
    fields = {}
    other_type = model.device_type != ELEVA_EU.device_type
    if _text(prop.get("workMode")) in _work_modes(model):
        fields["workMode"] = prop["workMode"]
    elif other_type and model.family is Family.ELEVA and "workMode" in prop:
        fields["workMode"] = None  # leaving it out would keep the old mode on screen
    fields |= {f: prop[f] for f, values in allowed.items() if _valid(prop.get(f), values)}
    if other_type:
        fields |= {f: None for f in _SPEEDS if f in prop and f not in fields}
    if fields.get("fanSpeedLevel") == _UNKNOWN_SPEED:
        fields["fanSpeedLevel"] = None
    return fields


def parse_eleva_eu(data):
    """Validate required control state; retain absent optional sensors as None."""
    if not isinstance(data, dict):
        raise ValueError("Invalid Eleva state")
    if not _valid(data.get("powerSwitch"), _SWITCH):
        raise ValueError("Invalid Eleva power state")
    if data.get("workMode") not in ELEVA_EU.modes:
        raise ValueError("Unknown Eleva mode")
    if not _valid(data.get("manualSpeedLevel"), ELEVA_EU.levels) or not _valid(
        data.get("fanSpeedLevel"), (0, *ELEVA_EU.levels, _UNKNOWN_SPEED)
    ):
        raise ValueError("Invalid Eleva speed")

    def check(fields, allowed, message):
        for field in fields:
            value = data.get(field)
            if value is not None and not _valid(value, allowed):
                raise ValueError(message)

    check(ACCESSORY_FIELDS, _SWITCH, "Invalid Eleva accessory switch state")
    check(
        ("filterLifePercent", "carbonFilterLifePercent"),
        _PERCENT,
        "Invalid Eleva filter percentage",
    )
    check(_measurements(ELEVA_EU), _MEASUREMENT, "Invalid Eleva air quality measurement")
    check(("AQLevel",), _AIR_LEVELS, "Invalid Eleva air quality level")
    result = deepcopy(data)
    # Missing/null means unknown, never an invented off state.
    result |= {field: data.get(field) for field in ACCESSORY_FIELDS}
    if data["fanSpeedLevel"] == _UNKNOWN_SPEED:
        result["fanSpeedLevel"] = None
    return result


def _quiet_period(data):
    settings = data.get("quietPeriod")
    if not isinstance(settings, dict) or not _valid(settings.get("quietPeriodSwitch"), _SWITCH):
        return None
    if settings["quietPeriodSwitch"] == 0:
        return "off"
    kind = settings.get("modeIdx")
    return ("light", "scheduled")[kind] if _valid(kind, (0, 1)) else None


def _measurements(model):
    return _MEASUREMENTS.get(model.family, _PARTICLES)


def _work_modes(model):
    """Preset key by cloud work mode; eco is not a work mode."""
    return {PET_MODES.get(key, key): key for key in model.modes if key != "eco"}


def integer(value):
    """A whole number written as text or as a decimal, as an integer; the rest unchanged."""
    if type(value) is float and value.is_integer():
        return int(value)
    if type(value) is str and re.fullmatch(r"[0-9]{1,9}", value):
        return int(value)
    return value


def _valid(value, allowed):
    """An integer among the allowed ones; True and False are not numbers here."""
    return type(value) is int and value in allowed


def _text(value):
    return value if isinstance(value, str) else None
