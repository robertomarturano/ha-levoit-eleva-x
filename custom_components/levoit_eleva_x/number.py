# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Native countdown control; zero cancels an identified timer."""

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.const import UnitOfTime
from homeassistant.exceptions import ServiceValidationError
from pyvesync.const import DeviceStatus

from .const import DOMAIN
from .coordinator import PurifierConfigEntry
from .eleva import Eleva300X, LibraryPurifierV2
from .entity import PurifierEntity, setup_discovery
from .localization import CONF_LANGUAGE, language_preference, localized_key
from .native_timer import MAX_TIMER_MINUTES, StatusTimerState

PARALLEL_UPDATES = 1


async def async_setup_entry(hass, entry: PurifierConfigEntry, async_add_entities):
    setup_discovery(
        entry,
        async_add_entities,
        lambda c, k, d: (
            [PurifierNativeTimer(c, k, d)]
            if isinstance(d, (Eleva300X, LibraryPurifierV2)) and "timer" in d.model.functions
            else []
        ),
    )


class PurifierNativeTimer(PurifierEntity, NumberEntity):
    _attr_translation_key = "native_timer"
    _attr_device_class = NumberDeviceClass.DURATION
    _attr_native_unit_of_measurement = UnitOfTime.MINUTES
    _attr_native_min_value = 0
    _attr_native_max_value = MAX_TIMER_MINUTES
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, "native_timer")

    @property
    def usable(self):
        return super().usable and self.device.native_timer.available

    @property
    def native_value(self):
        if not self.device or not self.device.native_timer.available:
            return None
        timer = self.device.native_timer.timer
        return timer["total"] / 60 if timer is not None else 0

    @property
    def capability_attributes(self):
        return {
            **super().capability_attributes,
            "levoit_native_timer": 1,
            CONF_LANGUAGE: language_preference(self.coordinator.config_entry.options),
        }

    @property
    def extra_state_attributes(self):
        device = self.device
        timer = device.native_timer if device else None
        observed = timer.timer if timer and timer.available else None
        ends_at = timer.ends_at if timer else None
        attributes = {
            "timer_active": observed is not None if timer and timer.available else None,
            "timer_remaining_seconds": observed["remain"] if observed else None,
            "timer_ends_at": ends_at.isoformat() if ends_at is not None else None,
            "timer_pending": timer.waiting if timer else False,
            "timer_confirmation": timer.result if timer else "none",
            "purifier_on": device.state.device_status == DeviceStatus.ON if device else False,
        }
        if isinstance(timer, StatusTimerState):
            # Their confirmation takes minutes: the popup must not block Stop meanwhile.
            attributes["timer_can_stop"] = timer.can_stop
        return attributes

    async def async_set_native_value(self, value):
        if value > 0 and self.device.native_timer.timer is not None:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key=localized_key(
                    "timer_active", self.coordinator.config_entry.options
                ),
            )
        # A value shown in hours or seconds comes back as a fraction of a minute. Zero cancels
        # a timer, so only a real zero may become one.
        await self.command("set_native_timer", max(1, round(value)) if value > 0 else 0)
