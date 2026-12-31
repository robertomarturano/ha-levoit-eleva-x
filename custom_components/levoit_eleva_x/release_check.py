# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Tell the user that a new release of a custom integration is on GitHub. Installs nothing.

One file on its own, to copy into any custom integration of the same author: name, installed
version and domain come from the manifest. In the update.py of the integration:

    async def async_setup_entry(hass, entry, async_add_entities):
        await async_setup_release_check(
            hass, entry, async_add_entities, "owner/repository",
            enabled=entry.options.get("check_releases", True), translation_key="release_check",
        )

It also needs Platform.UPDATE, a name for the entity in the translations and, if wanted, the
option. For those who copy the files by hand: with HACS or the Marketplace, which tell already,
it does nothing. It asks GitHub once a day, without an account.
"""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

import aiohttp
from awesomeversion import AwesomeVersion
from homeassistant.components.update import UpdateEntity, UpdateEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_call_later, async_track_time_interval
from homeassistant.loader import Integration, async_get_integration

RELEASE_CHECK_VERSION = "1.0.3"  # of this file, to know which copy an integration has
FIRST_CHECK = timedelta(minutes=5)  # not among everything else that starts
CHECK_INTERVAL = timedelta(hours=24)
MANAGERS = ("hacs", "marketplace")


@dataclass(frozen=True)
class Release:
    """What is shown of a release."""

    version: str
    url: str
    notes: str


async def async_latest_release(session: aiohttp.ClientSession, repository: str) -> Release | None:
    """Latest full release, neither draft nor pre-release; None when it cannot be known."""
    try:
        async with session.get(
            f"https://api.github.com/repos/{repository}/releases/latest",
            headers={"Accept": "application/vnd.github+json"},
            timeout=aiohttp.ClientTimeout(total=30),
        ) as response:
            if response.status != 200:
                return None
            answer = await response.json()
        version = AwesomeVersion(answer["tag_name"].removeprefix("v"))
        if not version.valid or not version[:1].isdigit():
            return None
    except TimeoutError, aiohttp.ClientError, AttributeError, KeyError, TypeError, ValueError:
        return None
    releases = f"https://github.com/{repository}/releases"
    url = str(answer.get("html_url"))
    if not url.lower().startswith(f"{releases}/".lower()):
        url = releases
    return Release(str(version), url, answer.get("body") or "")


def managed_elsewhere(hass: HomeAssistant, name: str) -> bool:
    """HACS and the Marketplace make a device for each download, with the name of the project."""
    registry = dr.async_get(hass)
    return any(
        device.name == name and device.model == "integration"
        for manager in MANAGERS
        for entry in hass.config_entries.async_entries(manager)
        for device in dr.async_entries_for_config_entry(registry, entry.entry_id)
    )


async def async_setup_release_check(
    hass: HomeAssistant,
    entry: ConfigEntry[Any],
    async_add_entities: AddConfigEntryEntitiesCallback,
    repository: str,
    *,
    enabled: bool,
    translation_key: str,
) -> None:
    """Add the entity, or remove the one left when it is off or not needed."""
    integration = await async_get_integration(hass, entry.domain)
    unique_id = f"{entry.unique_id or entry.entry_id}_release_check"
    if enabled and not managed_elsewhere(hass, integration.name):
        async_add_entities([ReleaseCheck(integration, repository, unique_id, translation_key)])
        return
    registry = er.async_get(hass)
    if entity_id := registry.async_get_entity_id("update", entry.domain, unique_id):
        registry.async_remove(entity_id)


class ReleaseCheck(UpdateEntity):
    """The installed version beside the latest one published."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_supported_features = UpdateEntityFeature.RELEASE_NOTES

    def __init__(
        self, integration: Integration, repository: str, unique_id: str, translation_key: str
    ) -> None:
        self._repository = repository
        self._notes: str | None = None
        self._attr_unique_id = unique_id
        self._attr_translation_key = translation_key
        self._attr_title = integration.name
        self._attr_installed_version = str(integration.version)

    async def async_added_to_hass(self) -> None:
        """Restore what was known and start the checks."""
        await super().async_added_to_hass()
        # What was known before a restart, so that a notice does not go away and come back.
        if (last := await self.async_get_last_state()) is not None:
            self._attr_latest_version = last.attributes.get("latest_version")
            self._attr_release_url = last.attributes.get("release_url")
        timers: list[Callable[[], None]] = [
            async_call_later(self.hass, FIRST_CHECK, self._async_check),
            async_track_time_interval(self.hass, self._async_check, CHECK_INTERVAL),
        ]

        def stop() -> None:
            while timers:
                timers.pop()()

        self.async_on_remove(stop)
        # A set-up that fails after this point does not remove the entity.
        if entry := self.platform.config_entry:
            entry.async_on_unload(stop)

    async def _async_check(self, _now: datetime) -> None:
        # Through Home Assistant, which leaves out a second update while one is running.
        await self.async_device_update(warning=False)
        self.async_write_ha_state()

    async def async_update(self) -> None:
        """Ask GitHub: at the daily check, and with "Check for updates" of Home Assistant."""
        session = async_get_clientsession(self.hass)
        if (release := await async_latest_release(session, self._repository)) is None:
            return  # nothing published, or GitHub not reached: the next check will tell
        self._notes = release.notes
        self._attr_latest_version = release.version
        self._attr_release_url = release.url

    async def async_release_notes(self) -> str | None:
        """Text of the release, as written on GitHub."""
        return self._notes
