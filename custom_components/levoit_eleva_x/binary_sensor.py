# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Reserved reported-power stand-in: enabled for unknown purifiers, disabled otherwise."""

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.helpers.entity import EntityCategory

from .api import on_value
from .coordinator import PurifierConfigEntry
from .entity import PurifierEntity, is_read_only, setup_discovery

PARALLEL_UPDATES = 0


async def async_setup_entry(hass, entry: PurifierConfigEntry, async_add_entities):
    setup_discovery(
        entry,
        async_add_entities,
        lambda coordinator, key, device: [PurifierReportedPower(coordinator, key, device)],
    )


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
