# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Turn a user request into the exact cloud command of a purifier: method and data.

Pure functions: nothing is sent here. A value or function the model does not have raises
ValueError, so that a wrong request stops before any traffic. Bodies: tests on
hardware and pyvesync 3.4.2 for the existing functions, pyvesync 3.6.0 for the pet odor models,
the VeSync app 6.0.30 for angle, profile and quiet period.
"""

from .models import Family, Model

Command = tuple[str, dict]

ANGLES = (45, 60, 75, 90)
# Auto profiles a status may show, and those the app offers per family (VeSync app 6.0.30).
PROFILES = ("default", "quiet", "efficient", "eco")
_FAMILY_PROFILES = {
    Family.EVEREST: ("default", "eco"),
    Family.VITAL: ("default", "quiet", "efficient"),
}
PET_MODES = {
    "odor_quiet": "odorShieldQuiet",
    "odor_balanced": "odorShieldBalanced",
    "odor_performance": "odorShieldPerformance",
}

# Core, 131 and Sprout stay on the pyvesync classes; Core and 131 use other bodies.
_FAMILIES = (Family.ELEVA, Family.EVEREST, Family.VITAL, Family.PET)
_SWITCHES = {
    "power": ("setSwitch", "powerSwitch"),
    "display": ("setDisplay", "screenSwitch"),
    "child_lock": ("setChildLock", "childLockSwitch"),
    "light_detection": ("setLightDetection", "lightDetectionSwitch"),
    "mute": ("setBuzzer", "buzzerSwitch"),  # 1 = muted
}
_SCREEN_SCHEDULED = 2  # screenOnType; 1 = always on
_QUIET_LIGHT, _QUIET_SCHEDULED = 0, 1  # quietPeriod.modeIdx
_DAY = 86_400
QUIET_OPTIONS = ("off", "light", "scheduled")


class MissingSettings(ValueError):
    """The status lacks settings the command must send back."""


class MissingTimes(MissingSettings):
    """The status has no valid start and end of the quiet period."""


def switch(model: Model, function: str, on: bool, status: dict | None = None) -> Command:
    """Power, display, child_lock, light_detection or mute (`on` = muted).

    The pet odor models take the display and lock settings with the switch: they are copied
    from `status`, the raw getPurifierStatus result, and never guessed.
    """
    if type(on) is not bool:
        raise ValueError("Explicit boolean required")
    if function not in _SWITCHES:
        raise ValueError(f"Not a switch: {function}")
    _require(model, function)
    method, field = _SWITCHES[function]
    data = {field: int(on)}
    if function == "power":
        data["switchIdx"] = 0
    elif model.family is Family.PET and function == "display" and on:
        data |= _copied(status, "screenPreference", "screenOnType")
        if data["screenOnType"] == _SCREEN_SCHEDULED:
            data |= _copied(status, "screenPreference", "screenStartTime", "screenEndTime")
    elif model.family is Family.PET and function == "child_lock":
        data |= _copied(
            status, "childLockPreference", "childLockAutoSwitch", "childLockAutoSwitchTime"
        )
    return method, data


def level(model: Model, value: int) -> Command:
    """A manual level; it also selects the manual mode."""
    _require(model, "level")
    if type(value) is not int or value not in model.levels:
        raise ValueError(f"{model.name} has no level {value}")
    return "setLevel", {"levelIdx": 0, "levelType": "wind", "manualSpeedLevel": value}


def mode(model: Model, value: str) -> Command:
    """A work mode, by preset key. "eco" is a profile and the Eleva "turbo" is level 4."""
    _require(model, "mode")
    if value == "eco" or value not in model.modes:
        raise ValueError(f"{model.name} has no work mode {value}")
    return "setPurifierMode", {"workMode": PET_MODES.get(value, value)}


def profile(model: Model, value: str, room_size: int) -> Command:
    """The profile of the auto mode; `room_size` as last reported."""
    if value not in _FAMILY_PROFILES.get(model.family, ()):
        raise ValueError(f"{model.name} has no auto profile {value}")
    if type(room_size) is not int or room_size < 0:
        raise ValueError("Invalid room size")
    return "setAutoPreference", {"autoPreferenceType": value, "roomSize": room_size}


def angle(model: Model, degrees: int) -> Command:
    """The vent angle in degrees."""
    _require(model, "angle")
    if type(degrees) is not int or degrees not in ANGLES:
        raise ValueError(f"No vent angle of {degrees} degrees")
    return "setFanRotate", {"fanRotateAngle": degrees}


def quiet_period(model: Model, option: str, status: dict) -> Command:
    """Quiet period "off", following the "light", or "scheduled" at the times set in the app.

    `status` is the raw getPurifierStatus result. "off" keeps the reported kind of period. The
    stored times always go with it when they are known (the body with two keys is unproven on
    the 500X); the scheduled kind cannot be sent without them.
    """
    _require(model, "quiet_period")
    if option == "light":
        kind = _QUIET_LIGHT
    elif option == "scheduled":
        kind = _QUIET_SCHEDULED
    elif option == "off":
        kind = _copied(status, "quietPeriod", "modeIdx")["modeIdx"]
        if kind not in (_QUIET_LIGHT, _QUIET_SCHEDULED):
            raise MissingSettings(f"Unknown quiet period kind {kind}")
    else:
        raise ValueError(f"Unknown quiet period option {option}")
    data = {"quietPeriodSwitch": int(option != "off"), "modeIdx": kind}
    try:
        data |= _quiet_times(status)
    except MissingTimes:
        if kind == _QUIET_SCHEDULED:
            raise
    return "setQuietPeriod", data


def _quiet_times(status):
    try:
        times = _copied(status, "quietPeriod", "startTime", "endTime")
    except MissingSettings as err:
        raise MissingTimes(str(err)) from None
    start, end = times.values()
    if not (0 <= start < _DAY and 0 <= end < _DAY) or start == end:
        raise MissingTimes("Invalid quiet period times")
    return times


def _require(model, function):
    if model.family not in _FAMILIES or function not in model.functions:
        raise ValueError(f"{model.name} has no {function} command")


def _copied(status, section, *fields):
    """Settings to send back unchanged; one that is missing or not an integer raises."""
    settings = status.get(section) if isinstance(status, dict) else None
    if not isinstance(settings, dict) or any(type(settings.get(f)) is not int for f in fields):
        raise MissingSettings(f"{section} is missing from the status")
    return {field: settings[field] for field in fields}
