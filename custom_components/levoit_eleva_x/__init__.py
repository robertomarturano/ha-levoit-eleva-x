# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""VeSync Purifiers custom integration."""

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers.device_registry import DeviceEntry

from .api import AuthenticationError, ConnectionError
from .client_identity import async_client_label
from .const import APP_NAME, CONF_CLIENT_NAME, DATA_WRITTEN, DEFAULT_ENTRY_TITLE, DOMAIN
from .coordinator import (
    PurifierConfigEntry,
    PurifierCoordinator,
    async_sync_unknown_issues,
    create_client,
)
from .firmware import DATA_FIRMWARE, FirmwareCheck
from .frontend import async_setup_timer_frontend
from .localization import localized_key
from .mapping import MappingController
from .mapping_store import async_remove_mapping_store
from .outcome import UnconfirmedNotices, async_dismiss_notices
from .support import SupportController, async_remove_support_store

PLATFORMS = [
    Platform.FAN,
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.SELECT,
    Platform.BUTTON,
    Platform.NUMBER,
    Platform.BINARY_SENSOR,
    Platform.UPDATE,
]


async def async_setup_entry(hass: HomeAssistant, entry: PurifierConfigEntry) -> bool:
    if entry.title in ("VeSync Purifiers", APP_NAME):
        hass.config_entries.async_update_entry(entry, title=DEFAULT_ENTRY_TITLE)
    label = await async_client_label(hass)
    client = create_client(hass, {**entry.data, CONF_CLIENT_NAME: label})
    try:
        await client.login()
    except AuthenticationError:
        raise ConfigEntryAuthFailed(
            translation_domain=DOMAIN,
            translation_key=localized_key("authentication_required", entry.options),
        ) from None
    except ConnectionError:
        raise ConfigEntryNotReady(
            translation_domain=DOMAIN,
            translation_key=localized_key("cloud_unavailable", entry.options),
        ) from None
    # Before the first read, so that a status which still lags does not drop them.
    # In memory only: a reload finds them, a restart does not. The same object serves the client
    # before the reload, whose last command may be answered after it. An entry left unloaded
    # keeps its values until their deadline: set up again within it, after the app set the old
    # value back, the next sibling command would repeat ours.
    kept = hass.data.setdefault(DATA_WRITTEN, {})
    client.share_written(kept.setdefault(entry.entry_id, client.written))
    coordinator = PurifierCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    coordinator.support = await SupportController.async_setup(hass, entry, coordinator)
    # Runs on unload and also when a later setup step fails; a second call is a no-op.
    entry.async_on_unload(coordinator.support.async_unload)
    # Before the platforms, so mapped entities can read the Store at setup.
    coordinator.mapping = await MappingController.async_setup(hass, entry, coordinator)
    entry.async_on_unload(coordinator.mapping.async_unload)
    coordinator.notices = await UnconfirmedNotices.async_setup(hass, entry, client)
    coordinator.firmware = FirmwareCheck(hass, entry, coordinator)
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await async_setup_timer_frontend(hass, entry)
    coordinator.firmware.async_start()
    return True


async def async_unload_entry(hass: HomeAssistant, entry: PurifierConfigEntry) -> bool:
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded and entry.runtime_data.mapping is not None:
        await entry.runtime_data.mapping.async_unload()
    if unloaded and entry.runtime_data.support is not None:
        await entry.runtime_data.support.async_unload()
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: PurifierConfigEntry) -> None:
    hass.data.get(DATA_WRITTEN, {}).pop(entry.entry_id, None)
    hass.data.get(DATA_FIRMWARE, {}).pop(entry.entry_id, None)
    async_dismiss_notices(hass, entry)
    await async_remove_support_store(hass, entry.entry_id)
    await async_remove_mapping_store(hass, entry.entry_id)
    async_sync_unknown_issues(hass, entry, set())


async def async_remove_config_entry_device(
    hass: HomeAssistant, entry: PurifierConfigEntry, device_entry: DeviceEntry
) -> bool:
    """Let the user delete a purifier only when the account no longer lists it.

    Never done by itself: the list comes from an unofficial cloud and may be incomplete. The
    confirmed mappings stay stored, so a purifier that returns finds them.
    """
    coordinator = getattr(entry, "runtime_data", None)
    if coordinator is None or not coordinator.last_update_success:
        return False
    keys = {key for domain, key in device_entry.identifiers if domain == DOMAIN}
    listed = coordinator.client.listed_keys()
    # An empty list may be a fault of the cloud: it proves nothing.
    if not listed or keys & listed:
        return False
    for key in keys:
        coordinator.forget_device(key)
    return True
