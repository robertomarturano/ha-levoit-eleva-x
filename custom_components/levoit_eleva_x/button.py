# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Account-scoped configuration controls, available even if a purifier is offline."""

from homeassistant.components.button import ButtonEntity
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.entity import EntityCategory

from .const import DOMAIN, MARKER_CHANGES
from .coordinator import PurifierConfigEntry
from .entity import (
    DiscoveryMarkerEntity,
    MappingSessionEntity,
    prepare_discovery_markers,
    prepare_mapping_session,
    register_mapping_session,
    setup_discovery,
)
from .localization import localized_key

PARALLEL_UPDATES = 1


async def async_setup_entry(hass, entry: PurifierConfigEntry, async_add_entities):
    async_add_entities([CloudReauthenticateButton(entry)])
    markers = prepare_discovery_markers(hass, entry)
    prepare_mapping_session(hass, entry)
    register_mapping_session(
        entry,
        async_add_entities,
        "button",
        lambda c, k, d: [cls(c, k, d) for cls in MAPPING_BUTTONS],
    )
    setup_discovery(
        entry,
        async_add_entities,
        lambda c, k, d: [DiscoveryMarkerButton(c, k, d)] if markers else [],
    )


class CloudReauthenticateButton(ButtonEntity):
    _attr_translation_key = "reauthenticate_cloud"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, entry):
        self.coordinator = entry.runtime_data
        self._attr_translation_key = localized_key("reauthenticate_cloud", entry.options)
        self._attr_unique_id = f"{entry.unique_id or entry.entry_id}_reauthenticate_cloud"

    async def async_press(self):
        await self.coordinator.async_reauthenticate_cloud()


class DiscoveryMarkerButton(DiscoveryMarkerEntity, ButtonEntity):
    """Marks the moment a change was made in the app; sends nothing to the purifier."""

    _attr_translation_key = "discovery_marker"

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, "discovery_marker")

    async def async_press(self):
        support = self.support
        change = support.marker_choice.get(self.key, MARKER_CHANGES[0])
        if not support.record_marker(self.key, change):
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key=localized_key(
                    "discovery_inactive", self.coordinator.config_entry.options
                ),
            )
        support.marker_choice.pop(self.key, None)
        self.coordinator.async_update_listeners()


class MappingButton(MappingSessionEntity, ButtonEntity):
    """One step of the mapping session; the controller ignores a press out of phase."""

    suffix = ""

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, self.suffix)


class MappingStartButton(MappingButton):
    suffix = "mapping_start"

    async def async_press(self):
        mapping = self.mapping
        function_id = mapping.selected_id()
        if function_id is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key=localized_key(
                    "mapping_refused", self.coordinator.config_entry.options
                ),
            )
        await mapping.async_start_function(function_id)


class MappingTryButton(MappingButton):
    suffix = "mapping_try"

    async def async_press(self):
        await self.mapping.async_consent()


class MappingConfirmButton(MappingButton):
    suffix = "mapping_confirm"

    async def async_press(self):
        await self.mapping.async_confirm()


class MappingRejectButton(MappingButton):
    suffix = "mapping_reject"

    async def async_press(self):
        await self.mapping.async_reject()


class MappingCancelButton(MappingButton):
    suffix = "mapping_cancel"

    async def async_press(self):
        await self.mapping.async_cancel()


MAPPING_BUTTONS = (
    MappingStartButton,
    MappingTryButton,
    MappingConfirmButton,
    MappingRejectButton,
    MappingCancelButton,
)
