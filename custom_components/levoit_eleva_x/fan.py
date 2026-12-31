# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Purifiers represented as Home Assistant fans."""

from homeassistant.components.fan import FanEntity, FanEntityFeature
from homeassistant.exceptions import ServiceValidationError

from .api import level_to_percentage, on_value, percentage_to_level
from .const import CONF_ALEXA_SPEED_NUMBERS, DOMAIN
from .coordinator import PurifierConfigEntry
from .eleva_protocol import TURBO, TURBO_LEVEL, is_eleva, presented_mode
from .entity import PurifierEntity, is_read_only, setup_discovery
from .localization import localized_key

PARALLEL_UPDATES = 1


async def async_setup_entry(hass, entry: PurifierConfigEntry, async_add_entities):
    setup_discovery(
        entry,
        async_add_entities,
        lambda c, k, d: [] if is_read_only(d) else [PurifierFan(c, k, d)],
    )


def slider_levels(device):
    """The speeds of the slider: as in the app, Turbo of an Eleva is only a preset."""
    if device is None:
        return []
    levels = list(device.fan_levels)
    return [level for level in levels if level != TURBO_LEVEL] if is_eleva(device) else levels


class PurifierFan(PurifierEntity, FanEntity):
    _attr_name = None
    _attr_translation_key = "purifier"
    _stepping = False  # a computed percentage, never a spoken number

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, "fan")
        self._attr_supported_features = FanEntityFeature.TURN_ON | FanEntityFeature.TURN_OFF
        if device.fan_levels:
            self._attr_supported_features |= FanEntityFeature.SET_SPEED
        if device.modes:
            self._attr_supported_features |= FanEntityFeature.PRESET_MODE

    @property
    def is_on(self):
        return on_value(self.device_value("device_status"))

    @property
    def speed_count(self):
        return len(slider_levels(self.device))

    @property
    def percentage(self):
        if self.is_on is False:
            return 0
        if self.device is None:
            return None
        return level_to_percentage(self.device_value("fan_level"), slider_levels(self.device))

    @property
    def preset_modes(self):
        if not self.device:
            return []
        modes = list(self.device.modes)
        if is_eleva(self.device):
            modes.append(TURBO)
        return modes

    @property
    def preset_mode(self):
        mode = self.device_value("mode")
        if self.device and is_eleva(self.device):
            mode = presented_mode(mode, self.device_value("fan_set_level"))
        return mode if mode in self.preset_modes else None

    async def async_turn_on(self, percentage=None, preset_mode=None, **kwargs):
        if preset_mode is not None:
            await self.async_set_preset_mode(preset_mode)
        elif percentage is not None:
            await self.async_set_percentage(percentage)
        else:
            await self.command("turn_on")

    async def async_turn_off(self, **kwargs):
        await self.command("turn_off")

    async def async_set_percentage(self, percentage):
        if percentage == 0:
            await self.async_turn_off()
            return
        levels = slider_levels(self.device)
        # "Set it to 2" arrives from Alexa as 20 % or as 2 %.
        spoken = percentage if percentage <= len(levels) else percentage / 10
        from_alexa = (
            self.coordinator.config_entry.options.get(CONF_ALEXA_SPEED_NUMBERS)
            and not self._stepping
        )
        shown = self.percentage if from_alexa else None
        try:
            if from_alexa and spoken in range(1, len(levels) + 1):
                level = levels[int(spoken) - 1]
            else:
                level = percentage_to_level(percentage, levels)
                if shown and percentage == shown - 10 and level != levels[0]:
                    # "Lower it" arrives as ten points less, often the same speed.
                    level = levels[levels.index(percentage_to_level(shown, levels)) - 1]
        except ValueError:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key=localized_key(
                    "invalid_speed", self.coordinator.config_entry.options
                ),
            ) from None
        # Eleva setLevel already selects manual mode. set_mode('manual') would
        # send another setLevel with the previous speed, causing two beeps.
        # The other V2 purifiers behave the same.
        if (
            "manual" in self.preset_modes
            and not is_eleva(self.device)
            and not getattr(self.device, "speed_selects_manual", False)
        ):
            await self.command("set_mode", "manual")
        await self.command("set_fan_speed", level)

    @property
    def _above_slider(self):
        """Running faster than the top speed of the slider, so without a percentage."""
        if self.is_on is not True or self.percentage is not None:
            return False
        level, levels = self.device_value("fan_level"), slider_levels(self.device)
        above = level is not None and bool(levels) and level > levels[-1]
        return above or self.preset_mode == TURBO

    async def async_increase_speed(self, percentage_step=None):
        # Home Assistant takes a missing percentage for zero: up would be the first speed,
        # and down would switch the purifier off.
        if not self._above_slider:
            self._stepping = True
            try:
                await super().async_increase_speed(percentage_step)
            finally:
                self._stepping = False

    async def async_decrease_speed(self, percentage_step=None):
        if self._above_slider:
            await self.async_set_percentage(100)
            return
        self._stepping = True
        try:
            await super().async_decrease_speed(percentage_step)
        finally:
            self._stepping = False

    async def async_set_preset_mode(self, preset_mode):
        if preset_mode not in self.preset_modes:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key=localized_key(
                    "unsupported_preset", self.coordinator.config_entry.options
                ),
            )
        if preset_mode == TURBO and self.device and is_eleva(self.device):
            # Eleva setLevel already selects manual: one command, one beep. Models with a
            # native turbo mode use set_mode below.
            await self.command("set_fan_speed", TURBO_LEVEL)
            return
        if preset_mode == "manual" and self.device and is_eleva(self.device):
            await self.command("set_fan_speed")  # the stored speed, never Turbo
            return
        await self.command("set_mode", preset_mode)
