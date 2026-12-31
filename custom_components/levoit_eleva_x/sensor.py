# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Reported measurements and separate, translated owner-defined quality bands."""

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import PERCENTAGE, UnitOfDensity, UnitOfTime
from homeassistant.helpers.entity import EntityCategory
from pyvesync.const import DeviceStatus

from .api import on_value, state_value
from .coordinator import PurifierConfigEntry
from .eleva import Eleva300X, LibraryPurifierV2
from .eleva_protocol import is_eleva, presented_mode
from .entity import (
    MappingSessionEntity,
    PurifierEntity,
    is_read_only,
    is_registered,
    prepare_mapping_session,
    register_mapping_session,
    setup_discovery,
)
from .mapping_session import Phase
from .quality import AIR_LEVEL_OPTIONS, PM_THRESHOLDS, QUALITY_OPTIONS, air_level_key, pm_quality
from .vesync.models import get_model, verification

PARALLEL_UPDATES = 0
SENSORS = {
    "filter_life": (None, PERCENTAGE),
    "carbon_filter_life": (None, PERCENTAGE),
    "aqi": (SensorDeviceClass.AQI, None),
    "pm1": (SensorDeviceClass.PM1, UnitOfDensity.MICROGRAMS_PER_CUBIC_METER),
    "pm25": (SensorDeviceClass.PM25, UnitOfDensity.MICROGRAMS_PER_CUBIC_METER),
    "pm10": (SensorDeviceClass.PM10, UnitOfDensity.MICROGRAMS_PER_CUBIC_METER),
    "air_quality_level": (None, None),
}


async def async_setup_entry(hass, entry: PurifierConfigEntry, async_add_entities):
    def wanted(key, device, field, suffix):
        """Reported now, or already the user's and readable on this purifier."""
        return state_value(device, field) is not None or (
            hasattr(device.state, field) and is_registered(hass, "sensor", f"{key}_{suffix}")
        )

    def factory(c, k, d):
        entities = [
            PurifierSensor(c, k, d, field) for field in SENSORS if wanted(k, d, field, field)
        ]
        entities.extend(
            PurifierQualitySensor(c, k, d, field)
            for field in PM_THRESHOLDS
            if wanted(k, d, field, f"{field}_quality")
        )
        if is_eleva(d):
            entities.append(PurifierFanLevelSensor(c, k, d))
            entities.append(PurifierCurrentModeSensor(c, k, d))
        if isinstance(d, (Eleva300X, LibraryPurifierV2)) and "timer" in d.model.functions:
            entities.append(PurifierNativeTimerRemaining(c, k, d))
            entities.append(PurifierNativeTimerEnd(c, k, d))
        if not is_read_only(d):
            entities.append(PurifierModelVerification(c, k, d))
        return entities

    setup_discovery(entry, async_add_entities, factory)
    prepare_mapping_session(hass, entry)
    register_mapping_session(
        entry,
        async_add_entities,
        "sensor",
        lambda c, k, d: [MappingStatusSensor(c, k, d)],
    )


class PurifierSensor(PurifierEntity, SensorEntity):
    def __init__(self, coordinator, key, device, field):
        super().__init__(coordinator, key, device, field)
        self.field = field
        self._attr_translation_key = field
        self._attr_device_class, self._attr_native_unit_of_measurement = SENSORS[field]
        self._translated_level = field == "air_quality_level" and is_eleva(device)
        if self._translated_level:
            self._attr_device_class = SensorDeviceClass.ENUM
            self._attr_options = list(AIR_LEVEL_OPTIONS)
        if field in PM_THRESHOLDS:
            self._attr_state_class = SensorStateClass.MEASUREMENT
        if field == "filter_life" and is_eleva(device):
            self._attr_translation_key = "hepa_filter_life"
        if field in ("filter_life", "carbon_filter_life"):
            self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self):
        value = self.device_value(self.field)
        return air_level_key(value) if self._translated_level else value


class PurifierQualitySensor(PurifierEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = list(QUALITY_OPTIONS)

    def __init__(self, coordinator, key, device, field):
        super().__init__(coordinator, key, device, f"{field}_quality")
        self.field = field
        self._attr_translation_key = f"{field}_quality"

    @property
    def native_value(self):
        return pm_quality(self.field, self.device_value(self.field))


class PurifierFanLevelSensor(PurifierEntity, SensorEntity):
    _attr_translation_key = "current_fan_level"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, "current_fan_level")

    @property
    def native_value(self):
        device = self.device
        if device is None:
            return None
        level = device.reported_fan_level
        power = device.last_list_power or device.last_details_power
        # Do not present a retained nonzero level as currently running when off.
        # A missing/255 report stays unknown; do not synthesize zero from power.
        if power == DeviceStatus.OFF and level != 0:
            return None
        return level


CURRENT_MODE_OPTIONS = ["off", "manual", "auto", "sleep", "turbo"]


class PurifierCurrentModeSensor(PurifierEntity, SensorEntity):
    """Current mode as the app shows it: off, manual, auto, sleep or turbo (Eleva only)."""

    _attr_translation_key = "current_mode"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = CURRENT_MODE_OPTIONS

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, "current_mode")

    @property
    def native_value(self):
        if not self.device:
            return None
        if on_value(self.device_value("device_status")) is False:
            return "off"
        mode = presented_mode(self.device_value("mode"), self.device_value("fan_set_level"))
        return mode if mode in CURRENT_MODE_OPTIONS else None


class PurifierNativeTimerRemaining(PurifierEntity, SensorEntity):
    _attr_translation_key = "native_timer_remaining"
    _attr_device_class = SensorDeviceClass.DURATION
    _attr_native_unit_of_measurement = UnitOfTime.SECONDS

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, "native_timer_remaining")

    @property
    def usable(self):
        return super().usable and self.device.native_timer.available

    @property
    def native_value(self):
        if not self.device or not self.device.native_timer.available:
            return None
        timer = self.device.native_timer.timer
        return timer["remain"] if timer is not None else 0


class PurifierNativeTimerEnd(PurifierEntity, SensorEntity):
    """When the native timer turns the purifier off, from the last cloud remain."""

    _attr_translation_key = "native_timer_end"
    _attr_device_class = SensorDeviceClass.TIMESTAMP

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, "native_timer_end")

    @property
    def usable(self):
        return super().usable and self.device.native_timer.available

    @property
    def native_value(self):
        if not self.device:
            return None
        return self.device.native_timer.ends_at


VERIFICATION_OPTIONS = ["verified", "partly_verified", "not_verified"]


class PurifierModelVerification(PurifierEntity, SensorEntity):
    """How much of this model was accepted on hardware, from the model table."""

    _attr_translation_key = "model_verification"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_options = VERIFICATION_OPTIONS

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, "model_verification")

    @property
    def native_value(self):
        return verification(get_model(self.device.device_type)) if self.device else None


class MappingStatusSensor(MappingSessionEntity, SensorEntity):
    """Phase of the mapping session; the translated state is the plain sentence."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = [str(phase) for phase in Phase]

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, "mapping_status")

    @property
    def native_value(self):
        phase = self.mapping.phase if self.mapping else None
        return None if phase is None else str(phase)

    @property
    def extra_state_attributes(self):
        if not self.mapping:
            return None
        attrs = self.mapping.status_attributes()
        return {
            name: attrs[name]
            for name in (
                "function",
                "field",
                "old",
                "new",
                "candidate",
                "remaining_s",
                "put_back_in_app",
                "reason",
            )
        }
