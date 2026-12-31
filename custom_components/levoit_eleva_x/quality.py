# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Owner-defined presentation bands; not a regulatory air-quality index."""

from math import isfinite

PM_THRESHOLDS = {"pm1": (4, 42, 76), "pm25": (5, 50, 90), "pm10": (15, 120, 195)}
QUALITY_OPTIONS = ("excellent", "fair", "poor", "very_poor")
AIR_LEVEL_OPTIONS = ("1", "2", "3", "4")


def pm_quality(field, value):
    """Classify nonnegative measurements, preserving unknown/invalid values."""
    if field not in PM_THRESHOLDS or type(value) not in (int, float):
        return None
    try:
        if not isfinite(value) or value < 0:
            return None
    except OverflowError:
        return None
    for limit, quality in zip(PM_THRESHOLDS[field], QUALITY_OPTIONS, strict=False):
        if value <= limit:
            return quality
    return QUALITY_OPTIONS[-1]


def air_level_key(value):
    """Translate display values while preserving existing HA state strings 1-4."""
    return str(value) if type(value) is int and 1 <= value <= 4 else None
