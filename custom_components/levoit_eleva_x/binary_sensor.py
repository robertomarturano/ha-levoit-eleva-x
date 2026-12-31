# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Light of the room, and power as reported (enabled only for unknown purifiers)."""

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.helpers.entity import EntityCategory

from .api import on_value
from .coordinator import PurifierConfigEntry
from .entity import PurifierEntity, is_read_only, is_reported, setup_discovery

PARALLEL_UPDATES = 0


async def async_setup_entry(hass, entry: PurifierConfigEntry, async_add_entities):
    def factory(coordinator, key, device):
        entities = [PurifierReportedPower(coordinator, key, device)]
        # The cloud can report the reading of a sensor the model does not have.
        has_sensor = hasattr(device, "room_lit") and "light_detection" in device.model.functions
        if has_sensor and is_reported(
            hass, "binary_sensor", device, "light_detection_status", f"{key}_ambient_light"
        ):
            entities.append(PurifierAmbientLight(coordinator, key, device))
        return entities

    setup_discovery(entry, async_add_entities, factory)


class PurifierAmbientLight(PurifierEntity, BinarySensorEntity):
    """On in a lit room, from the sensor that turns the display off in the dark."""

    _attr_translation_key = "ambient_light"
    _attr_device_class = BinarySensorDeviceClass.LIGHT
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, "ambient_light")

    @property
    def is_on(self):
        # The setting changes at once with a command, before a status can tell the reading.
        if not self.device or not on_value(self.device_value("light_detection_switch")):
            return None
        return self.device.room_lit


class PurifierReportedPower(PurifierEntity, BinarySensorEntity):
    """Power as last reported by the cloud, read from the shared state; no extra request.

    An unknown purifier has no control, so this is its only power presentation. For supported
    purifiers it only reserves the unique-ID suffix and stays disabled.
    """

    _attr_translation_key = "reported_power"
    _attr_device_class = BinarySensorDeviceClass.POWER
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, "reported_power")
        self._attr_entity_registry_enabled_default = is_read_only(device)

    @property
    def is_on(self):
        return on_value(self.device_value("device_status"))
