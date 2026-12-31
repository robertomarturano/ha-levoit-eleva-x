# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Shared polling and safe command error handling."""

import asyncio
import logging
import re
from datetime import timedelta
from inspect import signature

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import (
    ConfigEntryAuthFailed,
    HomeAssistantError,
    ServiceValidationError,
)
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import (
    AuthenticationError,
    CommandError,
    CommandRejected,
    ConnectionError,
    DisplayCommandBlocked,
    LoginExpired,
    MuteWaiting,
    PurifierClient,
    PurifierOff,
    QuietTimesUnknown,
    RateLimited,
    SettingsUnknown,
    TimerActive,
    TimerNotFound,
    count_held_read,
)
from .client_identity import async_client_label
from .const import (
    CLOUD_ERROR_GRACE,
    CONF_CLIENT_NAME,
    CONF_CONFIRMATION_TIMEOUT,
    CONF_COUNTRY,
    DEFAULT_CONFIRMATION_TIMEOUT,
    DOMAIN,
    LIST_INTERVAL,
    STATUS_INTERVAL,
)
from .devices import async_reconcile_devices
from .eleva import Eleva300X, PurifierManager
from .localization import localized_key
from .mapping_catalog import table_function
from .state_sync import CONFIRMATION_DELAYS
from .unknown import UnknownPurifier, safe_model
from .vesync.models import Evidence, get_model

try:  # From Home Assistant 2026.12: logged once as information, not as an error.
    from homeassistant.helpers.update_coordinator import UpdateFailedUnreachable
except ImportError:
    UpdateFailedUnreachable = UpdateFailed

_LOGGER = logging.getLogger(__name__)

UNKNOWN_ISSUE_PREFIX = "unknown_purifier_"


def unknown_issue_id(entry_id, model):
    """One ID per entry and model; anything outside letters, digits, - and _ becomes _."""
    return f"{UNKNOWN_ISSUE_PREFIX}{entry_id}_" + re.sub(r"[^A-Za-z0-9_-]", "_", str(model))


# From Home Assistant 2026.11 the issue is hidden with a disabled entry and deleted with it.
_ISSUE_HAS_ENTRY = "config_entry_id" in signature(ir.async_create_issue).parameters


@callback
def async_sync_unknown_issues(hass, entry, models):
    """One non-fixable issue per model with an admitted unknown purifier in the device list.

    An offline device keeps its reading and so its issue; the issue is removed only when no
    admitted unknown purifier of that model is listed any more, or with the entry. Not on
    unload: a reload would forget that the user ignored it.
    """
    wanted = {unknown_issue_id(entry.entry_id, model): model for model in models}
    for issue_id, model in wanted.items():
        ir.async_create_issue(
            hass,
            DOMAIN,
            issue_id,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=localized_key("unknown_purifier", entry.options),
            translation_placeholders={"model": model},
            **({"config_entry_id": entry.entry_id} if _ISSUE_HAS_ENTRY else {}),
        )
    ours = unknown_issue_id(entry.entry_id, "")
    for domain, issue_id in list(ir.async_get(hass).issues):
        if domain == DOMAIN and issue_id.startswith(ours) and issue_id not in wanted:
            ir.async_delete_issue(hass, DOMAIN, issue_id)


# Client method -> function of the model table. Mode and mapped writes depend on the value.
METHOD_FUNCTIONS = {
    "turn_on": "power",
    "turn_off": "power",
    "set_fan_speed": "level",
    "toggle_display": "display",
    "toggle_child_lock": "child_lock",
    "toggle_light_detection": "light_detection",
    "set_nightlight_mode": "night_light",
    "set_native_timer": "timer",
    "set_audio_mute": "mute",
    "set_fan_angle": "angle",
    "set_quiet_period": "quiet_period",
}


def used_function(method, args):
    """The function of the model table a command uses.

    None for a mapping the user confirmed: it has been tried on that purifier.
    """
    if method == "set_mode":
        return "eco" if args[0] == "eco" else "mode"
    if method == "set_mapped_field":
        mapping = args[0]
        return table_function(mapping["function"]) if mapping.get("builtin") else None
    return METHOD_FUNCTIONS.get(method)


def create_client(hass: HomeAssistant, data: dict) -> PurifierClient:
    return PurifierClient(
        PurifierManager(
            username=data[CONF_USERNAME],
            password=data[CONF_PASSWORD],
            country_code=data[CONF_COUNTRY],
            time_zone=hass.config.time_zone,
            session=async_get_clientsession(hass),
            redact=True,
            client_name=data.get(CONF_CLIENT_NAME, "HA-admin"),
        )
    )


type PurifierConfigEntry = ConfigEntry[PurifierCoordinator]


class PurifierCoordinator(DataUpdateCoordinator):
    config_entry: PurifierConfigEntry

    def __init__(self, hass: HomeAssistant, entry: PurifierConfigEntry, client: PurifierClient):
        self.client = client
        self.client.command_state.confirmation_window = entry.options.get(
            CONF_CONFIRMATION_TIMEOUT, DEFAULT_CONFIRMATION_TIMEOUT
        )
        self._command_refresh_tasks = {}
        self._last_good_refresh = None
        self._cloud_error_logged = False
        self.held_list_reads = {"episodes": 0, "last": None}  # for the diagnostics
        self.support = None
        self.mapping = None
        self.notices = None
        self.firmware = None
        self._offline = set()
        # Unique IDs already given to Home Assistant, one set per platform setup.
        self.known_entities: list[set[str]] = []
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            config_entry=entry,
            update_interval=timedelta(seconds=LIST_INTERVAL),
        )
        self.apply_polling(support=False)

    def forget_device(self, key):
        """The user deleted this purifier: if it returns, its entities are created again."""
        for known in self.known_entities:
            known -= {unique_id for unique_id in known if unique_id.startswith(f"{key}_")}

    def apply_polling(self, *, support):
        """Fast list every cycle; slow status every STATUS_INTERVAL, or every cycle in support."""
        self.update_interval = timedelta(seconds=LIST_INTERVAL)
        self.client.status_interval = None if support else STATUS_INTERVAL

    async def _async_update_data(self):
        try:
            readings = await self.client.refresh()
        except AuthenticationError as err:
            self._mapping_refresh_done(err)
            raise ConfigEntryAuthFailed(
                translation_domain=DOMAIN,
                translation_key=localized_key("authentication_required", self.config_entry.options),
            ) from None
        except ConnectionError as err:
            self._mapping_refresh_done(err)
            if not self._hold_cloud_error(err):
                raise self._cloud_unavailable(err) from None
            return self.data
        self._mapping_refresh_done(None)
        self._list_read_ok(readings)
        self._log_availability(readings)
        async_reconcile_devices(self.hass, self.config_entry, readings)
        models = {
            safe_model(reading.device)
            for reading in readings.values()
            if isinstance(reading.device, UnknownPurifier)
        }
        async_sync_unknown_issues(self.hass, self.config_entry, models)
        self._tell_unconfirmed(readings)
        return readings

    @callback
    def _tell_unconfirmed(self, keys):
        if self.notices is not None:
            self.notices.update(keys)

    def _mapping_refresh_done(self, error):
        """Tell a running mapping session how the refresh ended (a rate limit ends it)."""
        if self.mapping is not None:
            self.mapping.refresh_done(error)

    def _log_availability(self, readings):
        """One line when a purifier becomes unavailable and one when it is back."""
        for key, reading in readings.items():
            if reading.online and key in self._offline:
                self._offline.discard(key)
                _LOGGER.info("%s is available again", reading.device.device_type)
            elif not reading.online and key not in self._offline:
                self._offline.add(key)
                _LOGGER.info("%s is unavailable", reading.device.device_type)

    def _list_read_ok(self, readings, *, confirming=False):
        """A good device list, periodic or after a command, ends an episode of list errors."""
        if not any(reading.held for reading in readings.values()):
            # A held state is already old: it must not restart the 90 s of a list error.
            self._last_good_refresh = dt_util.utcnow()
        # At the end of a longer outage Home Assistant writes the line, but only for its own read.
        held_episode = self._cloud_error_logged and self.last_update_success
        if held_episode or (confirming and not self.last_update_success):
            _LOGGER.info("VeSync cloud read works again")
        self._cloud_error_logged = False

    @callback
    def _publish(self, readings):
        """Show new values without postponing the periodic read of the list."""
        self.data = readings
        self.async_update_listeners()

    @callback
    def device_read_done(self, key, readings):
        """Publish a read of one purifier; on an Eleva it read the list too."""
        reading = readings.get(key)
        if reading is not None:
            self._tell_unconfirmed((key,))
        if reading is not None and not isinstance(reading.device, Eleva300X):
            self._publish(readings)
            return
        if reading is not None:
            self._list_read_ok(readings, confirming=True)
        self.async_set_updated_data(readings)

    def _hold_cloud_error(self, err):
        """A transient cloud error keeps the last state briefly; a rate limit never."""
        last = self._last_good_refresh
        if (
            isinstance(err, RateLimited)
            or self.data is None
            or last is None
            or dt_util.utcnow() - last > timedelta(seconds=CLOUD_ERROR_GRACE)
        ):
            return False
        if not self._cloud_error_logged:
            _LOGGER.info(
                "VeSync cloud read failed (%s); keeping the last state for up to %s s",
                err or "no details",
                CLOUD_ERROR_GRACE,
            )
            self._cloud_error_logged = True
            count_held_read(self.held_list_reads)
        return True

    def _cloud_unavailable(self, err):
        """A request limit is an answer of the cloud: it stays an error in the log."""
        kind = UpdateFailed if isinstance(err, RateLimited) else UpdateFailedUnreachable
        return kind(
            translation_domain=DOMAIN,
            translation_key=localized_key("cloud_unavailable", self.config_entry.options),
        )

    @callback
    def _set_cloud_unavailable(self, err):
        """After a read of ours. Home Assistant would always log an error."""
        if isinstance(err, RateLimited):
            self.async_set_update_error(self._cloud_unavailable(err))
            return
        self.last_exception = self._cloud_unavailable(err)
        if self.last_update_success:
            _LOGGER.info("VeSync cloud is unavailable")
            self.last_update_success = False
            self.async_update_listeners()

    async def _read_after_command(self, key):
        """Read the purifier again now, although its last status is recent."""
        self.client.forget_status(key)
        await self.async_request_refresh()

    async def async_command(self, key, method, *args):
        try:
            await self.client.command(key, method, *args)
        except AuthenticationError:
            self.config_entry.async_start_reauth(self.hass)
            await self._read_after_command(key)
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key=localized_key("authentication_required", self.config_entry.options),
            ) from None
        except LoginExpired:
            # This read renews the session; only its refusal asks for the credentials.
            await self._read_after_command(key)
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key=localized_key("login_expired", self.config_entry.options),
            ) from None
        except DisplayCommandBlocked:
            await self._read_after_command(key)
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key=localized_key("display_interlocked", self.config_entry.options),
            ) from None
        except SettingsUnknown:
            await self._read_after_command(key)
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key=localized_key("settings_unknown", self.config_entry.options),
            ) from None
        except QuietTimesUnknown:
            await self._read_after_command(key)
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key=localized_key("quiet_times_unknown", self.config_entry.options),
            ) from None
        except TimerActive:
            await self._read_after_command(key)
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key=localized_key("timer_active", self.config_entry.options),
            ) from None
        except TimerNotFound:
            await self._read_after_command(key)
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key=localized_key("timer_not_found", self.config_entry.options),
            ) from None
        except MuteWaiting:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key=localized_key("mute_waiting", self.config_entry.options),
            ) from None
        except PurifierOff:
            # Only the vent angle is refused this way.
            await self._read_after_command(key)
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key=localized_key("angle_requires_on", self.config_entry.options),
            ) from None
        except (ConnectionError, CommandError) as err:
            # Reconcile even a partially completed action, but never assume success.
            await self._read_after_command(key)
            unverified = isinstance(err, CommandRejected) and self._unverified(
                key, err.function or used_function(method, args)
            )
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key=localized_key(
                    "command_failed_unverified" if unverified else "command_failed",
                    self.config_entry.options,
                ),
            ) from None
        if self._shutdown_requested:
            return  # answered after the unload: nobody is left to read for
        if self.client.has_pending(key):
            # Publish the acknowledged value before any stale cloud read can undo it.
            self._publish(dict(self.client.readings))
            previous = self._command_refresh_tasks.get(key)
            if previous is not None:
                previous.cancel()
            task = self.hass.async_create_background_task(
                self._async_confirm_command(key),
                f"{DOMAIN} command confirmation",
            )
            self._command_refresh_tasks[key] = task
        else:
            await self._read_after_command(key)

    def _unverified(self, key, function):
        """Whether the function used was never accepted on hardware for this model."""
        reading = self.client.readings.get(key)
        model = get_model(reading.device.device_type) if reading else None
        return (
            model is not None
            and function is not None
            and model.functions.get(function) is not Evidence.VERIFIED
        )

    async def _async_confirm_command(self, key):
        try:
            for delay in CONFIRMATION_DELAYS:
                await asyncio.sleep(delay)
                if not self.client.has_pending(key):
                    return
                try:
                    readings = await self.client.refresh_device(key)
                except AuthenticationError:
                    self.config_entry.async_start_reauth(self.hass)
                    self.async_set_update_error(
                        ConfigEntryAuthFailed(
                            translation_domain=DOMAIN,
                            translation_key=localized_key(
                                "authentication_required", self.config_entry.options
                            ),
                        )
                    )
                    return
                except ConnectionError as err:
                    if self._hold_cloud_error(err):
                        continue
                    self._set_cloud_unavailable(err)
                    return
                self.device_read_done(key, readings)
                if not self.client.has_pending(key):
                    return
        finally:
            if self._command_refresh_tasks.get(key) is asyncio.current_task():
                self._command_refresh_tasks.pop(key, None)

    async def async_reauthenticate_cloud(self):
        """Force new credentials without reloading HA or commanding a purifier."""
        tasks = list(self._command_refresh_tasks.values())
        self._command_refresh_tasks.clear()
        for task in tasks:
            task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        try:
            self.client.manager.client_name = await async_client_label(self.hass)
            account = await self.client.reauthenticate()
            if self.config_entry.unique_id and account != self.config_entry.unique_id:
                self.client.manager.auth.clear_credentials()
                self.client.manager.enabled = False
                raise AuthenticationError
        except AuthenticationError:
            self.config_entry.async_start_reauth(self.hass)
            self.async_set_update_error(
                ConfigEntryAuthFailed(
                    translation_domain=DOMAIN,
                    translation_key=localized_key(
                        "authentication_required", self.config_entry.options
                    ),
                )
            )
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key=localized_key("reauthentication_failed", self.config_entry.options),
            ) from None
        except ConnectionError as err:
            self._set_cloud_unavailable(err)
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key=localized_key("cloud_unavailable", self.config_entry.options),
            ) from None
        await self.async_refresh()
        if not self.last_update_success:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key=localized_key("refresh_failed", self.config_entry.options),
            )

    async def async_shutdown(self):
        tasks = list(self._command_refresh_tasks.values())
        self._command_refresh_tasks.clear()
        for task in tasks:
            task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        await super().async_shutdown()
