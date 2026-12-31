# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Nightlight, vent angle and mapped choices, each only on the models that have it."""

from homeassistant.components.select import SelectEntity
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.entity import EntityCategory

from .const import DOMAIN, MARKER_CHANGES
from .coordinator import PurifierConfigEntry
from .entity import (
    DiscoveryMarkerEntity,
    MappedEntity,
    MappingSessionEntity,
    PurifierEntity,
    SettingsEntity,
    is_read_only,
    mapped_entity_ok,
    mapped_options,
    prepare_discovery_markers,
    prepare_mapping_session,
    register_mapping_session,
    setup_discovery,
    setup_mapped,
)
from .library_purifier import LibraryPurifierV2
from .localization import localized_key
from .vesync.commands import ANGLES, QUIET_OPTIONS
from .vesync.models import get_model

PARALLEL_UPDATES = 1
QUIET_FIELD = "quietPeriod.quietPeriodSwitch"


def _has_quiet_period(coordinator, key, device):
    """Not beside a switch the user mapped on the same setting."""
    model = get_model(device.device_type)
    if model is None or "quiet_period" not in model.functions:
        return False
    mapping = coordinator.mapping
    stored = mapping.store.mappings_for(key).get(QUIET_FIELD) if mapping else None
    return stored is None or not mapped_entity_ok(stored)


async def async_setup_entry(hass, entry: PurifierConfigEntry, async_add_entities):
    markers = prepare_discovery_markers(hass, entry)
    prepare_mapping_session(hass, entry)
    register_mapping_session(
        entry,
        async_add_entities,
        "select",
        lambda c, k, d: [MappingFunctionSelect(c, k, d)],
    )
    setup_mapped(entry, async_add_entities, "select", MappedSelect)
    setup_discovery(
        entry,
        async_add_entities,
        lambda c, k, d: (
            (
                [NightlightSelect(c, k, d)]
                if not is_read_only(d) and d.supports_nightlight and d.nightlight_modes
                else []
            )
            + (
                [FanAngleSelect(c, k, d)]
                if isinstance(d, LibraryPurifierV2) and "angle" in d.model.functions
                else []
            )
            + ([QuietPeriodSelect(c, k, d)] if _has_quiet_period(c, k, d) else [])
            + ([DiscoveryChangeSelect(c, k, d)] if markers else [])
        ),
    )


class NightlightSelect(PurifierEntity, SelectEntity):
    _attr_translation_key = "nightlight"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, "nightlight")
        self._attr_options = list(device.nightlight_modes)

    @property
    def current_option(self):
        value = self.device_value("nightlight_status")
        return value if value in self.options else None

    async def async_select_option(self, option):
        if option not in self.options:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key=localized_key(
                    "unsupported_nightlight", self.coordinator.config_entry.options
                ),
            )
        await self.command("set_nightlight_mode", option)


class FanAngleSelect(PurifierEntity, SelectEntity):
    """Vent angle in degrees, as in the app. Never turns the purifier on."""

    _attr_translation_key = "fan_angle"
    _attr_options = [str(degrees) for degrees in ANGLES]

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, "fan_angle")

    @property
    def current_option(self):
        value = str(self.device_value("fan_rotate_angle"))
        return value if value in self.options else None

    async def async_select_option(self, option):
        await self.command("set_fan_angle", int(option))


class QuietPeriodSelect(SettingsEntity, SelectEntity):
    """Quiet period of the Eleva; its times are set in the app and sent back unchanged."""

    _attr_translation_key = "quiet_period"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_options = list(QUIET_OPTIONS)

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, "quiet_period")

    @property
    def current_option(self):
        return self.device_value("quiet_period")

    async def async_select_option(self, option):
        async with self.coordinator.client.mapped_lock:
            self.refuse_during_mapping()
            if not await self.fresh_read():
                raise self.refusal("command_failed")
            await self.command("set_quiet_period", option)


class DiscoveryChangeSelect(DiscoveryMarkerEntity, SelectEntity):
    """Which change was just made in the app; read by the mark-change button."""

    _attr_translation_key = "discovery_change"
    _attr_options = list(MARKER_CHANGES)

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, "discovery_change")

    @property
    def current_option(self):
        return self.support.marker_choice.get(self.key, MARKER_CHANGES[0])

    async def async_select_option(self, option):
        self.support.marker_choice[self.key] = option
        self.async_write_ha_state()


class MappingFunctionSelect(MappingSessionEntity, SelectEntity):
    """Function to map next: the ticked ones not yet finished, shown by label."""

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, "mapping_function")

    @property
    def options(self):
        return list(self.mapping.session_function_labels()) if self.mapping else []

    @property
    def current_option(self):
        mapping = self.mapping
        if mapping is None:
            return None
        selected = mapping.selected_id()
        for label, function_id in mapping.session_function_labels().items():
            if function_id == selected:
                return label
        return None

    async def async_select_option(self, option):
        function_id = self.mapping.session_function_labels().get(option)
        if function_id is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key=localized_key(
                    "mapping_refused", self.coordinator.config_entry.options
                ),
            )
        self.mapping.selected_function = function_id
        self.coordinator.async_update_listeners()


class MappedSelect(MappedEntity, SelectEntity):
    """Choice function mapped from the app: fixed names for the choices, writes the raw value."""

    def _choices(self):
        """Choice -> raw value in the mapping's order (1 and "1" would be equal)."""
        choices = {}
        for raw in mapped_options(self._mapping):
            choice = self.option_of(raw)
            if choice in choices:
                choice = f"{choice} ({raw})"
            choices[choice] = raw
        return choices

    @property
    def options(self):
        return list(self._choices())

    @property
    def current_option(self):
        value = self.shown_value
        for choice, raw in self._choices().items():
            if value is not None and raw == value and type(raw) is type(value):
                return choice
        return None

    async def async_select_option(self, option):
        raw = self._choices().get(option)
        if raw is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key=localized_key(
                    "command_failed", self.coordinator.config_entry.options
                ),
            )
        await self._write(raw)
