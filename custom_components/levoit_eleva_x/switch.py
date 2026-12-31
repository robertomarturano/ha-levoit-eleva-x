# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Controls backed by populated v3 state and implemented library methods."""

from homeassistant.components.switch import SwitchEntity
from homeassistant.helpers.entity import EntityCategory
from pyvesync.base_devices import VeSyncPurifier

from .api import on_value, state_value
from .coordinator import PurifierConfigEntry
from .eleva import Eleva300X
from .entity import (
    MappedEntity,
    PurifierEntity,
    is_read_only,
    is_registered,
    setup_discovery,
    setup_mapped,
)
from .native_audio import AudioMuteControl
from .vesync.models import get_model

PARALLEL_UPDATES = 1
# By function of the model table: state field and library method.
SWITCHES = {
    "display": ("display_set_status", "toggle_display"),
    "child_lock": ("child_lock", "toggle_child_lock"),
    "light_detection": ("light_detection_switch", "toggle_light_detection"),
}


async def async_setup_entry(hass, entry: PurifierConfigEntry, async_add_entities):
    def factory(c, k, d):
        if is_read_only(d):
            return []
        functions = get_model(d.device_type).functions
        entities = [
            PurifierSwitch(c, k, d, field)
            for field, (state, method) in SWITCHES.items()
            if field in functions
            and (state_value(d, state) is not None or is_registered(hass, "switch", f"{k}_{field}"))
            and getattr(type(d), method) is not getattr(VeSyncPurifier, method)
        ]
        if isinstance(d, AudioMuteControl) and "mute" in functions:
            entities.append(PurifierAudioMute(c, k, d))
        return entities

    setup_discovery(entry, async_add_entities, factory)
    setup_mapped(entry, async_add_entities, "switch", MappedSwitch)


class PurifierSwitch(PurifierEntity, SwitchEntity):
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, key, device, field):
        super().__init__(coordinator, key, device, field)
        self._attr_translation_key = field
        self.field = field
        self.state_key, self.method = SWITCHES[field]

    @property
    def usable(self):
        if not super().usable:
            return False
        if self.state_key == "display_set_status" and isinstance(self.device, Eleva300X):
            return self.device.display_allowed(
                pending=self.coordinator.client.command_state.has_pending(
                    self.key, ("light_detection_switch",)
                ),
            )
        return True

    @property
    def is_on(self):
        return on_value(self.device_value(self.state_key))

    async def async_turn_on(self, **kwargs):
        await self.command(self.method, True)

    async def async_turn_off(self, **kwargs):
        await self.command(self.method, False)


class PurifierAudioMute(PurifierEntity, SwitchEntity):
    """On means Audio muto enabled: device beeps are silenced."""

    _attr_translation_key = "audio_mute"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, "audio_mute")

    @property
    def usable(self):
        return (
            super().usable
            and self.device.native_audio.available
            and self.device.mute_allowed
            and on_value(self.device.state.device_status) is True
        )

    @property
    def is_on(self):
        audio = self.device.native_audio if self.device else None
        return audio.shown if audio and audio.available else None

    @property
    def extra_state_attributes(self):
        return {"command_confirmation": self.device.native_audio.result} if self.device else {}

    async def async_turn_on(self, **kwargs):
        await self.command("set_audio_mute", True)

    async def async_turn_off(self, **kwargs):
        await self.command("set_audio_mute", False)


class MappedSwitch(MappedEntity, SwitchEntity):
    """On/off function mapped from the app (0.8.0): reads the raw field, writes 1 or 0."""

    @property
    def is_on(self):
        value = self.shown_value
        return None if value is None else value in (1, True)

    async def async_turn_on(self, **kwargs):
        await self._write(1)

    async def async_turn_off(self, **kwargs):
        await self._write(0)
