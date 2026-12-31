# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Notices: a new release of the integration, and a new firmware of a purifier."""

from awesomeversion import AwesomeVersionCompareException
from homeassistant.components.update import UpdateDeviceClass, UpdateEntity
from homeassistant.helpers.restore_state import RestoredExtraData

from .const import CONF_CHECK_RELEASES, GITHUB_REPOSITORY
from .coordinator import PurifierConfigEntry
from .entity import PurifierEntity, is_read_only, is_registered, setup_discovery
from .firmware import firmware_id
from .localization import localized_key
from .release_check import async_setup_release_check
from .vesync.firmware import Firmware, Part, firmware_of

PARALLEL_UPDATES = 0


async def async_setup_entry(hass, entry: PurifierConfigEntry, async_add_entities):
    check = entry.runtime_data.firmware

    def factory(coordinator, key, device):
        """Only where VeSync tells the versions, or told them before."""
        if is_read_only(device):
            return []
        if key in check.versions or is_registered(hass, "update", firmware_id(key)):
            return [PurifierFirmware(coordinator, key, device)]
        return []

    setup_discovery(entry, async_add_entities, factory)
    await async_setup_release_check(
        hass,
        entry,
        async_add_entities,
        GITHUB_REPOSITORY,
        enabled=entry.options.get(CONF_CHECK_RELEASES, True),
        translation_key=localized_key("release_check", entry.options),
    )


def _saved(data) -> Firmware | None:
    """What was saved before a restart; up to 0.9.19 only the main part."""
    rows = data.get("parts", [[data.get("installed"), data.get("latest"), True]])
    if not isinstance(rows, list):
        return None
    return firmware_of(
        Part(row[0], row[1], row[2] is True)
        for row in rows
        if isinstance(row, list) and len(row) == 3
    )


class PurifierFirmware(PurifierEntity, UpdateEntity):
    """Installed and newest firmware. It installs nothing: that is done in the VeSync app."""

    _attr_translation_key = "firmware"
    _attr_device_class = UpdateDeviceClass.FIRMWARE

    def __init__(self, coordinator, key, device):
        super().__init__(coordinator, key, device, "firmware")

    async def async_added_to_hass(self):
        """After a restart, show the versions known before until the next check."""
        versions = self.coordinator.firmware.versions
        saved = await self.async_get_last_extra_data()
        if self.key not in versions and saved is not None:
            if (known := _saved(saved.as_dict())) is not None:
                versions[self.key] = known
        await super().async_added_to_hass()

    @property
    def extra_restore_state_data(self):
        """Saved apart: an unavailable state has no versions. 0.9.19 reads the first two."""
        if not self._versions:
            return RestoredExtraData({})
        parts = self._versions.parts
        return RestoredExtraData(
            {
                "installed": parts[0].installed,
                "latest": parts[0].latest,
                "parts": [[part.installed, part.latest, part.main] for part in parts],
            }
        )

    @property
    def _versions(self):
        return self.coordinator.firmware.versions.get(self.key)

    @property
    def entity_picture(self):
        """None, for its own icon: the default is the logo of the integration, not the purifier's."""
        return None

    @property
    def installed_version(self):
        return self._versions.installed if self._versions else None

    @property
    def latest_version(self):
        return self._versions.latest if self._versions else None

    def version_is_newer(self, latest_version, installed_version):
        """Whether any part has a newer firmware: Home Assistant cannot compare the whole text."""
        return any(self._part_is_newer(part) for part in self._versions.parts)

    def _part_is_newer(self, part):
        if part.latest == part.installed:
            return False
        try:
            return super().version_is_newer(part.latest, part.installed)
        except AwesomeVersionCompareException:
            return True  # different and not comparable: told, as Home Assistant does
