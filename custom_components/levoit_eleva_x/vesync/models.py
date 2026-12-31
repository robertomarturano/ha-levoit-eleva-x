# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Every purifier model we accept, one row per exact VeSync device type.

A row says what the model has and how well each function is established. Sources: pyvesync
3.4.2 (types accepted until 0.8.1), pyvesync 3.6.0 (newer Eleva and pet odor models), the
VeSync app 6.0.30 (what the app can send, not what a purifier accepts) and tests on
hardware, on LAP-C341S-WEU and LAP-EL551S-AEUR.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType


class Evidence(StrEnum):
    VERIFIED = "verified"  # accepted on hardware in our own tests
    CAPTURED = "captured"  # real traffic recorded by third parties (pyvesync PR 641 and 563)
    LIBRARY = "library"  # supported by pyvesync, not tested by us
    APP = "app"  # read from the VeSync app only


class Family(StrEnum):
    ELEVA = "eleva"
    EVEREST = "everest"
    VITAL = "vital"
    PET = "pet"
    CORE = "core"
    AIR131 = "131"
    SPROUT = "sprout"


@dataclass(frozen=True)
class Model:
    device_type: str
    name: str
    family: Family
    modes: tuple[str, ...]  # preset keys in display order, without "turbo" on the Eleva
    levels: tuple[int, ...]
    functions: Mapping[str, Evidence]
    evidence: Evidence
    timer: str | None  # "v2", "status" (timerRemain in the status, V2 commands) or None


def get_model(device_type: str) -> Model | None:
    """The row of this exact device type; a similar name is never enough."""
    return MODELS.get(device_type)


def verification(model: Model) -> str:
    """verified, partly_verified or not_verified, as shown to the user."""
    if all(evidence is Evidence.VERIFIED for evidence in model.functions.values()):
        return "verified"
    return "partly_verified" if model.evidence is Evidence.VERIFIED else "not_verified"


def _rows(
    name,
    family,
    device_types,
    *,
    modes,
    levels,
    functions,
    evidence=Evidence.LIBRARY,
    timer=None,
    overrides=None,
):
    """Rows that share their facts; `overrides` sets the evidence of single functions."""
    facts = dict.fromkeys(functions, evidence) | (overrides or {})
    return [
        Model(t, name, family, modes, levels, MappingProxyType(facts), evidence, timer)
        for t in device_types
    ]


_FAN = ("power", "mode", "level")
_BASE = (*_FAN, "display", "child_lock")

# Eleva
_ELEVA_NEW = (
    "auto_profile",
    "adaptive_start",
    "dynamic_manual",
    "dynamic_sleep",
    "quiet_period",
    "light_ring",
)
_ELEVA_ALL = (*_BASE, "light_detection", "mute", "timer", *_ELEVA_NEW)
_ELEVA_NO_MUTE = tuple(f for f in _ELEVA_ALL if f != "mute")
# The app has no light detection, mute or light ring for the C342S.
_ELEVA_C342S = tuple(f for f in _ELEVA_NO_MUTE if f not in ("light_detection", "light_ring"))
_ELEVA_NEW_FROM_APP = dict.fromkeys(_ELEVA_NEW, Evidence.APP)
# C341S-WUSZ and C511S-WUS: what pyvesync 3.6.0 drives there (power, mode, level, display,
# child lock, light detection, timer) is `library`. No mute: pyvesync ties them to the app's
# configurations of the C312S-WUSZ and C512S-WUS, which have none. The six functions of
# _ELEVA_NEW are set per type, where the rows are listed.
_ELEVA_PYVESYNC = dict.fromkeys((*_BASE, "light_detection", "timer"), Evidence.LIBRARY)


def _eleva(name, *device_types, functions=_ELEVA_ALL, evidence=Evidence.APP, overrides=None):
    return _rows(
        name,
        Family.ELEVA,
        device_types,
        modes=("manual", "auto", "sleep"),
        levels=(1, 2, 3, 4),  # 4 is shown as Turbo; inferred where the app is the only source
        functions=functions,
        evidence=evidence,
        timer="v2",
        overrides=overrides,
    )


# EverestAir and Vital
_V2 = (*_BASE, "light_detection", "timer")
# pyvesync 3.4.2 sends addTimerV2 with another body (enabled, tmgEvt). The form verified
# on the Eleva is used instead, by inference: hence `app`.
_V2_TIMER_FROM_APP = {"timer": Evidence.APP}


def _everest(*device_types, evidence=Evidence.LIBRARY, overrides=None):
    return _rows(
        "EverestAir",
        Family.EVEREST,
        device_types,
        modes=("sleep", "manual", "auto", "turbo", "eco"),
        levels=(1, 2, 3),
        functions=(*_V2, "angle", "eco"),
        evidence=evidence,
        timer="status",
        overrides=_V2_TIMER_FROM_APP
        | {"angle": Evidence.APP, "eco": Evidence.APP}
        | (overrides or {}),
    )


def _vital(name, *device_types):
    # The app also lists a "diy" mode on US units: not offered, as until 0.8.1.
    # pyvesync 3.4.2 lists no light detection for the 100S, but its status carries the
    # setting and the integration has always created the switch: kept.
    return _rows(
        name,
        Family.VITAL,
        device_types,
        modes=("sleep", "manual", "auto", "pet"),
        levels=(1, 2, 3, 4),
        functions=_V2,
        timer="status",
        overrides=_V2_TIMER_FROM_APP,
    )


def _pet(name, *device_types):
    # Sleep, mute and the timer come from pyvesync 3.6.0; automatic cleaning is not offered.
    return _rows(
        name,
        Family.PET,
        device_types,
        modes=("manual", "sleep", "odor_quiet", "odor_balanced", "odor_performance"),
        levels=(1, 2, 3),
        functions=(*_BASE, "mute", "timer"),
        timer="status",
    )


# Core, 131 and Sprout keep the pyvesync classes, corrected for Core and Sprout: only what
# those expose today.
def _core(name, *device_types, levels=(1, 2, 3), evidence=Evidence.LIBRARY):
    return _rows(
        name,
        Family.CORE,
        device_types,
        modes=("sleep", "manual", "auto"),
        levels=levels,
        functions=_BASE,
        evidence=evidence,
    )


def _air131(*device_types, functions):
    return _rows(
        "LV131S",
        Family.AIR131,
        device_types,
        modes=("sleep", "manual", "auto"),
        levels=(1, 2, 3),
        functions=functions,
    )


_ALL = (
    *_eleva(
        "Eleva 300X",
        "LAP-C341S-WEU",
        evidence=Evidence.VERIFIED,
        # The six new functions too (0.8.1 to 0.9.6).
    ),
    # PR 641 recorded health protect, quiet period and light ring on this type.
    *_eleva(
        "Eleva 300X",
        "LAP-C341S-WUSZ",
        functions=_ELEVA_NO_MUTE,
        evidence=Evidence.CAPTURED,
        overrides=_ELEVA_PYVESYNC | dict.fromkeys(_ELEVA_NEW, Evidence.CAPTURED),
    ),
    *_eleva("Eleva 300X", "LAP-C341S-WJP", "LAP-C341S-WAAR"),
    *_eleva("Eleva C312S", "LAP-C312S-WEUR"),
    *_eleva("Eleva C312S", "LAP-C312S-WUSZ", functions=_ELEVA_NO_MUTE),
    *_eleva("Eleva C342S", "LAP-C342S-WUSR", functions=_ELEVA_C342S),
    *_eleva("Eleva 500X", "LAP-C511S-WEU"),
    # Quiet period recorded on this type (pyvesync PR 563).
    *_eleva(
        "Eleva 500X",
        "LAP-C511S-WUS",
        functions=_ELEVA_NO_MUTE,
        evidence=Evidence.CAPTURED,
        overrides=_ELEVA_PYVESYNC | _ELEVA_NEW_FROM_APP | {"quiet_period": Evidence.CAPTURED},
    ),
    *_eleva("Eleva 500X", "LAP-C512S-WUS", functions=_ELEVA_NO_MUTE),
    *_eleva("Eleva 500Z", "LAP-C541S-WEU"),
    *_eleva("Eleva 500Z", "LAP-C542S-WUS", functions=_ELEVA_NO_MUTE),
    # Every function accepted on hardware (0.8.1 and 0.9.0).
    *_everest(
        "LAP-EL551S-AEUR",
        evidence=Evidence.VERIFIED,
        overrides=dict.fromkeys(("timer", "angle", "eco"), Evidence.VERIFIED),
    ),
    *_everest("LAP-EL551S-AUS", "LAP-EL551S-WEU", "LAP-EL551S-WUS"),
    *_vital(
        "Vital 100S",
        "LAP-V102S-AASR",
        "LAP-V102S-WUS",
        "LAP-V102S-WEU",
        "LAP-V102S-AUSR",
        "LAP-V102S-WJP",
        "LAP-V102S-AJPR",
        "LAP-V102S-AEUR",
    ),
    *_vital(
        "Vital 200S",
        "LAP-V201S-AASR",
        "LAP-V201S-WJP",
        "LAP-V201S-WEU",
        "LAP-V201S-WUS",
        "LAP-V201-AUSR",
        "LAP-V201S-AUSR",
        "LAP-V201S-AEUR",
    ),
    *_pet("Vital Pet", "LAP-P201S-WUS"),
    *_pet(
        "Vital Pet Pro",
        "LAP-P501S-WUSR",
        "LAP-P501S-AUSR",
        "LAP-P501S-AUKR",
        "LAP-P501S-AJPR",
        "LAP-P501S-AASR",
    ),
    # The app also refers to an auto mode on the 200S: not offered, as until 0.8.1.
    *_rows(
        "Core 200S",
        Family.CORE,
        ("Core200S", "LAP-C201S-AUSR", "LAP-C202S-WUSR"),
        modes=("sleep", "manual"),
        levels=(1, 2, 3),
        functions=(*_BASE, "night_light"),
    ),
    *_core(
        "Core 300S",
        "Core300S",
        "LAP-C301S-WJP",
        "LAP-C302S-WUSB",
        "LAP-C301S-WAAA",
        "LAP-C302S-WGC",
    ),
    *_core(
        "Core 400S",
        "Core400S",
        "LAP-C401S-WJP",
        "LAP-C401S-WUSR",
        "LAP-C401S-WAAA",
        levels=(1, 2, 3, 4),
    ),
    *_core("Core 400S", "LAP-C401S-WAEA", levels=(1, 2, 3, 4), evidence=Evidence.APP),
    *_core(
        "Core 600S",
        "Core600S",
        "LAP-C601S-WUS",
        "LAP-C601S-WUSR",
        "LAP-C601S-WEU",
        levels=(1, 2, 3, 4),
    ),
    *_air131("LV-PUR131S", functions=(*_FAN, "display")),
    *_air131("LV-RH131S-WM", "LV-RH131S", functions=_BASE),
    # Sprout: pyvesync lists a night light without any option, so none is offered.
    *_rows(
        "Sprout Air",
        Family.SPROUT,
        (
            "LAP-B851S-WEU",
            "LAP-B851S-WNA",
            "LAP-B851S-AEUR",
            "LAP-B851S-AUS",
            "LAP-B851S-WUS",
            "LAP-BAY-MAX01S",
        ),
        modes=("sleep", "manual", "auto"),
        levels=(1, 2, 3),
        functions=_BASE,
    ),
)

MODELS: Mapping[str, Model] = MappingProxyType({model.device_type: model for model in _ALL})
