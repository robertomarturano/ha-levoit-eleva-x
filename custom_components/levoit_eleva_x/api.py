# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Async pyvesync adapter (3.4.2 to 3.7.0), independently testable without HA.

Never infer compatibility from marketing names or pyvesync's fuzzy fallback.
"""

from __future__ import annotations

import asyncio
import copy
import logging
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from aiohttp import ClientError
from mashumaro.exceptions import InvalidFieldValue, MissingField
from pyvesync import VeSync
from pyvesync.base_devices import VeSyncPurifier
from pyvesync.const import ConnectionStatus, DeviceStatus
from pyvesync.models.vesync_models import RequestFirmwareModel
from pyvesync.utils.errors import (
    ErrorTypes,
    VeSyncAPIResponseError,
    VeSyncError,
    VeSyncLoginError,
    VeSyncRateLimitError,
    VeSyncServerError,
    VeSyncTokenError,
)
from pyvesync.utils.helpers import Helpers

from .const import CLOUD_ERROR_GRACE
from .eleva import (
    ADAPTERS,
    LISTED_FIELDS,
    Eleva300X,
    LibraryPurifierV2,
    temporary_fault,
)
from .eleva_protocol import DisplayInterlockError
from .guarded import ExpiredTokenWrite, is_refusal
from .library_log import install as filter_library_log
from .library_purifier import PowerRequiredError, TimerActiveError, TimerNotFoundError
from .mapped import CommandResult, MappedFieldState, MappedWrites
from .mapping_candidates import SIBLING_MIRRORS
from .native_audio import AudioMuteControl, MuteWaitingError
from .pet_purifier import SettingsUnknownError
from .state_sync import FIELD_ENTITIES, CommandStateTracker, WrittenSettings
from .unknown import UnknownPurifier
from .vesync.commands import MissingSettings, MissingTimes
from .vesync.firmware import ENDPOINT as FIRMWARE_ENDPOINT
from .vesync.firmware import Firmware, describe_answer, parse_firmware
from .vesync.models import get_model

_LOGGER = logging.getLogger(__name__)


def count_held_read(counter: dict) -> None:
    """A failed cloud read starts to be hidden by the last state (diagnostics)."""
    counter["episodes"] += 1
    counter["last"] = datetime.now(UTC).isoformat(timespec="seconds")


QUIET_KIND = "quietPeriod.modeIdx"  # status path
AUTH_ERRORS = (VeSyncLoginError, VeSyncTokenError)
NETWORK_ERRORS = (VeSyncError, ClientError, TimeoutError)
LIST_TIMEOUT = 30
FIRMWARE_TIMEOUT = 10  # a command waits for this request

filter_library_log()


class AuthenticationError(Exception):
    """Credentials require user intervention."""


class ConnectionError(Exception):
    """Cloud request failed (no raw payload attached)."""


class RequestRefused(ConnectionError):
    """The cloud answered no, or something else, to a request for information."""


class CommandError(Exception):
    """Command was rejected, unsupported, or device unavailable."""


class CommandTransportError(CommandError):
    """No answer (timeout, network): the command may or may not have reached the purifier."""


class CommandRejected(CommandError):
    """The cloud or the purifier answered no to the command.

    ``function`` names the function of the refused request when the method does not say it.
    """

    def __init__(self, message, function=None):
        super().__init__(message)
        self.function = function


class DisplayCommandBlocked(CommandError):
    """Display interlock prevents the command without a device write."""


class MuteWaiting(CommandError):
    """The last change of mute awaits confirmation; nothing was sent."""


class PurifierOff(CommandError):
    """The command needs the purifier on; nothing was sent."""


class SettingsUnknown(CommandError):
    """The status lacks settings the command must repeat; nothing was sent."""


class QuietTimesUnknown(CommandError):
    """The status has no valid quiet period times to send back; nothing was sent."""


class TimerActive(CommandError):
    """The purifier already lists an off timer; no other one was added."""


class TimerNotFound(CommandError):
    """The purifier lists no single off timer; nothing was deleted."""


class LoginExpired(CommandError):
    """The token had expired: the command was not carried out and is not sent again."""


class RateLimited(ConnectionError):
    """Cloud cooldown is active."""


@dataclass(frozen=True)
class Reading:
    """A device plus the validity of its most recent state request."""

    device: VeSyncPurifier
    online: bool
    held: bool = False  # online, but the status read failed and the state is the last one


def device_key(device: VeSyncPurifier) -> str:
    """CID and sub-device number are the upstream device identity."""
    return f"{device.cid}:{device.sub_device_no}"


def read_field(device: VeSyncPurifier, source: str, path: str) -> Any:
    """Raw cloud field by dotted path: source "status" (last valid getPurifierStatus result)
    or "list" (this cycle's deviceProp). Missing, wrong type or unknown source give None.
    """
    value = getattr(device, "raw_status" if source == "status" else "raw_list_prop", None)
    if source not in ("status", "list"):
        return None
    for part in path.split("."):
        if not isinstance(value, dict):
            return None
        value = value.get(part)
    return value


def is_supported(device) -> bool:
    """An exact accepted type, served by the class meant for its family."""
    model = get_model(device.device_type)
    return model is not None and isinstance(device, ADAPTERS.get(model.family, VeSyncPurifier))


def _failure(device, message) -> CommandError:
    """What a failed command was, from the last answer received during it."""
    info = getattr(device, "last_response", None)
    rejected = (
        is_refusal(info)
        and info.name != "BYPASS_DEVICE_IS_OFF"  # an off purifier is not an untried function
    )
    if not rejected:
        return CommandError(message)
    return CommandRejected(message, getattr(device, "refused_function", None))


def percentage_to_level(percentage: int, levels: list[int]) -> int:
    """Ordered speed buckets as in HA, but two of three speeds is 66 or 67 %.

    Alexa takes a rounded-down step from 100 %: 67 % has to be the speed below.
    Zero means a separate off command.
    """
    if not 1 <= percentage <= 100 or not levels:
        raise ValueError("Invalid percentage or speed list")
    count = len(levels)
    return next(level for n, level in enumerate(levels, 1) if percentage <= round(100 * n / count))


def level_to_percentage(level: int | None, levels: list[int]) -> int | None:
    if level not in levels:
        return None
    return (levels.index(level) + 1) * 100 // len(levels)


def check_response(device: VeSyncPurifier) -> bool:
    """pyvesync may return None on malformed/offline responses without raising."""
    response = device.last_response
    if response is not None:
        if response.error_type in (ErrorTypes.AUTHENTICATION, ErrorTypes.TOKEN_ERROR):
            raise AuthenticationError
        if response.error_type == ErrorTypes.RATE_LIMIT:
            raise VeSyncRateLimitError
        if response.error_type != ErrorTypes.SUCCESS:
            return False
    return device.state.connection_status == ConnectionStatus.ONLINE


class PurifierClient:
    """Serialize discovery, polling and control; never poll other product types."""

    def __init__(self, manager: VeSync, clock=time.monotonic) -> None:
        self.manager = manager
        self._clock = clock
        # None reads getPurifierStatus every cycle; otherwise the list alone in between.
        self.status_interval = None
        # Mapping: keys whose status is read every cycle and whose timer is not read.
        self.fast_status_keys: set[str] = set()
        # Mapping sets it: no getTimerV2 for any purifier (default reads it on an Eleva300X).
        self.skip_native_timer = False
        # Purifier of the running mapping session, also while it waits for the user.
        self.mapping_key: str | None = None
        # Mapped entities write one at a time; taken before ``lock``, never inside it.
        self.mapped_lock = asyncio.Lock()
        self.written = WrittenSettings(clock=lambda: self._clock())
        self._last_status = {}
        self._unreadable = set()  # keys whose malformed status is already in the log
        self._not_applied = set()  # keys whose last status pyvesync dropped without an error
        # First failed status read of a purifier still shown online.
        self._failing_since = {}
        self.held_status_reads = {"episodes": 0, "last": None}  # for the diagnostics
        self.firmware_answer = None  # how much was in the last one, for the diagnostics
        # Unknown purifiers awaiting admission: last failed read, retried at the status interval.
        self._admission_tries = {}
        self.lock = asyncio.Lock()
        # Unknown purifiers not yet admitted are intentionally absent from readings.
        self.readings: dict[str, Reading] = {}
        self.command_state = CommandStateTracker()
        # Mapped entities: (device key, field path) -> MappedFieldState (pending write).
        self.mapped_fields: dict[tuple[str, str], MappedFieldState] = {}
        self._cooldown_until = 0.0
        self._backoff = 30
        self._login_due = False  # a login without an answer: the next refresh does it again

    def share_written(self, written: WrittenSettings) -> None:
        """Use the settings kept for the config entry, on the clock of this client."""
        self.written = written
        written.clock = lambda: self._clock()

    def _check_cooldown(self) -> None:
        if time.monotonic() < self._cooldown_until:
            raise RateLimited("VeSync cooldown active")

    def _check_signed_in(self) -> None:
        """After a forced login that failed: nothing is sent, the next refresh signs in."""
        if not self.manager.auth.is_authenticated:
            raise LoginExpired("Signed out of VeSync")

    def _rate_limit(self) -> None:
        self._backoff = min(self._backoff * 2, 900)
        self._cooldown_until = time.monotonic() + self._backoff

    async def login(self) -> str:
        self._login_due = True
        try:
            async with asyncio.timeout(30):
                accepted = await self.manager.login()
        except NETWORK_ERRORS as err:
            fault = temporary_fault(err)
            if isinstance(fault, VeSyncRateLimitError):
                self._rate_limit()
                raise RateLimited("VeSync rate limit reached") from None
            if fault is not None or not isinstance(err, AUTH_ERRORS):
                raise ConnectionError(type(fault or err).__name__) from None
            accepted = False
        self._login_due = False
        if not accepted:
            raise AuthenticationError
        return self.manager.auth.account_id

    async def reauthenticate(self) -> str:
        """Discard the old local token and perform a fresh, serialized login.

        This does not claim to revoke a server-side session or access-history row.
        """
        async with self.lock:
            self._check_cooldown()
            self.manager.auth.clear_credentials()
            self.manager.enabled = False
            previous = self.command_state
            self.command_state = CommandStateTracker(
                confirmation_window=previous.confirmation_window
            )
            self.command_state.keep_unconfirmed(previous)
            # Dropped pending values stay in the state; only a status read removes them.
            self._last_status.clear()
            try:
                return await self.login()
            except AuthenticationError, ConnectionError:
                self.manager.auth.clear_credentials()
                self.manager.enabled = False
                raise

    def add_fast_status_key(self, key: str) -> None:
        self.fast_status_keys.add(key)

    def remove_fast_status_key(self, key: str) -> None:
        self.fast_status_keys.discard(key)

    async def _refresh_native_timer(self, device):
        # The other models show the remaining time in the status: no extra request.
        if not isinstance(device, Eleva300X) or device.model.timer != "v2":
            return
        if self.skip_native_timer or device_key(device) in self.fast_status_keys:
            return
        try:
            async with asyncio.timeout(20):
                await device.read_native_timer()
        except AUTH_ERRORS:
            raise
        except VeSyncRateLimitError:
            raise
        except NETWORK_ERRORS:
            device.native_timer.invalidate()

    def mapped_state(self, key: str, source: str, path: str) -> MappedFieldState:
        state = self.mapped_fields.get((key, path))
        if state is None or state.source != source:
            state = MappedFieldState(source, path, clock=self._clock)
            self.mapped_fields[(key, path)] = state
        return state

    def _reconcile_mapped(self, key, device, sources=("status", "list")):
        for (k, path), state in self.mapped_fields.items():
            waiting = state.pending or state.unconfirmed
            if k == key and waiting and state.source in sources:
                state.observe(read_field(device, state.source, path))
        if "status" in sources:
            self.written.observe(key, lambda path: read_field(device, "status", path))
        if "list" in sources:
            for path, mirror in SIBLING_MIRRORS.items():
                self.written.observe_list(key, path, read_field(device, "list", mirror))

    def note_written(self, key, path, value, *, certain=True, window=None, judged=False):
        """Remember a setting sent by a mapped command until the status shows it."""
        reading = self.readings.get(key)
        before = read_field(reading.device, "status", path) if reading else None
        window = window or self.command_state.confirmation_window
        self.written.record(key, path, value, before, window, certain=certain, judged=judged)

    def current_status(self, key, ignore=None):
        """Last status with the settings written since, and those settings by path.

        A setting whose command got no answer is removed, with its parent object: a command
        that needs it is then refused instead of guessing. ``ignore`` is the path about to be
        written.
        """
        reading = self.readings.get(key)
        status = copy.deepcopy(getattr(reading.device, "raw_status", None) if reading else None)
        if not isinstance(status, dict):
            return {}, {}
        written = {p: e for p, e in self.written.pending(key).items() if p != ignore}
        for path, entry in written.items():
            head, _, leaf = path.partition(".")
            if not entry.certain:
                status.pop(head, None)
            elif not leaf:
                status[head] = entry.value
            elif isinstance(status.get(head), dict):
                status[head][leaf] = entry.value
        return status, written

    def has_pending(self, key):
        reading = self.readings.get(key)
        return (
            self.command_state.has_pending(key)
            or bool(self.written.pending(key))
            or any(k == key and s.pending for (k, _), s in self.mapped_fields.items())
            or bool(
                reading
                and isinstance(reading.device, (Eleva300X, LibraryPurifierV2))
                and reading.device.native_timer.pending
            )
            or bool(
                reading
                and isinstance(reading.device, AudioMuteControl)
                and reading.device.native_audio.pending
            )
        )

    def unconfirmed(self, key):
        """Accepted commands that never showed up: entity suffix -> number of the outcome."""
        found = {}
        for name, number in self.command_state.unconfirmed(key).items():
            suffix = FIELD_ENTITIES.get(name, name)
            found[suffix] = max(number, found.get(suffix, 0))
        device = self.readings[key].device
        for suffix, attribute in (("audio_mute", "native_audio"), ("native_timer", "native_timer")):
            state = getattr(device, attribute, None)
            if state is not None and state.unconfirmed:
                found[suffix] = state.unconfirmed
        for (k, path), state in self.mapped_fields.items():
            if k == key and state.unconfirmed:
                found[f"field_{path}"] = state.unconfirmed
        return found

    def _listed_online(self, device):
        """Whether the last device list shows this purifier online."""
        if isinstance(device, (Eleva300X, LibraryPurifierV2)):
            return device.raw_list_prop is not None
        listed = getattr(self.manager, "listed_online", None)  # only ours remembers the list
        return listed is not None and listed(device)

    def _hold_failed_status(self, key, device):
        """Keep the last state after a transient status failure, for CLOUD_ERROR_GRACE.

        Only when this cycle's device list shows the purifier online: an offline purifier,
        an offline answer, an invalid status of our own classes and a mapping session never
        hold. A status that a pyvesync class cannot read or drops is a failed read.
        """
        previous = self.readings.get(key)
        incomplete = key in self._not_applied or key in self._unreadable
        if (
            isinstance(device, UnknownPurifier)
            or not self._listed_online(device)
            or key in self.fast_status_keys
            or key == self.mapping_key
            or previous is None
            or not previous.online
            or previous.device is not device
        ):
            return False
        info = device.last_response
        if info is not None and (
            info.error_type == ErrorTypes.DEVICE_OFFLINE
            or info.device_online is False
            or (info.error_type == ErrorTypes.SUCCESS and not incomplete)
        ):
            return False
        now = self._clock()
        since = self._failing_since.get(key)
        if since is None:
            since = self._failing_since[key] = now
            count_held_read(self.held_status_reads)
            if incomplete:
                reason = "incomplete status"
            else:
                reason = info.error_type if info is not None else "no answer"
            _LOGGER.info(
                "%s status read failed (%s); keeping the last state for up to %s s",
                device.device_type,
                reason,
                CLOUD_ERROR_GRACE,
            )
        if now - since >= CLOUD_ERROR_GRACE:
            return False
        device.state.connection_status = ConnectionStatus.ONLINE
        # A class that failed half way may have already written old values over the waiting ones.
        self.command_state.reapply(key, device.state)
        if isinstance(device, Eleva300X):
            listed = device.apply_list_snapshot()
            if listed is not None:
                self.command_state.reconcile(key, device.state, listed)
                self._reconcile_mapped(key, device, ("list",))
        return True

    async def _read_status(self, key, device):
        """Read the state of one purifier; False when the answer is no use.

        Some pyvesync classes raise on a malformed status: that concerns this purifier only.
        Others drop a status that lacks a field and report success: the state then still holds
        the old values, and the ones asked for, which must not confirm themselves.
        """
        if isinstance(device, LibraryPurifierV2):
            device.eco = self.written.eco(key, device.eco)
        device.last_response = None
        self._not_applied.discard(key)
        device.state.connection_status = ConnectionStatus.OFFLINE
        # The pyvesync classes set this one from every status they accept, and we never show it.
        device.state.display_status = None
        try:
            async with asyncio.timeout(20):
                await device.update()
        except (ValueError, LookupError, TypeError) as err:
            # Class only: the message can carry the received value.
            level = logging.DEBUG if key in self._unreadable else logging.WARNING
            self._unreadable.add(key)
            _LOGGER.log(level, "%s status unreadable (%s)", device.device_type, type(err).__name__)
            check_response(device)  # a refused login or a rate limit still counts
            device.state.connection_status = ConnectionStatus.OFFLINE
            return False
        self._unreadable.discard(key)
        readable = check_response(device)
        dropped = device.state.display_status is None and not isinstance(
            device, (Eleva300X, LibraryPurifierV2, UnknownPurifier)
        )
        if dropped:
            self._not_applied.add(key)
        return readable and not dropped

    def _reconcile_status(self, key, device):
        """Compare the waiting commands with the status just read."""
        self.command_state.reconcile(key, device.state)
        self._reconcile_mapped(key, device)

    async def _read_device_list(self):
        try:
            async with asyncio.timeout(LIST_TIMEOUT):
                found = await self.manager.get_devices()
        except (InvalidFieldValue, MissingField) as err:
            # pyvesync 3.4.2 parses an error answer before reading its code.
            # Name the field only: the message would carry the received value.
            raise ConnectionError(f"device list unparseable, field {err.field_name}") from None
        except (VeSyncAPIResponseError, VeSyncServerError) as err:
            # From pyvesync 3.5 the same answer ends here. An error of the cloud, not of one
            # purifier. The kind only: the text can carry what the cloud answered.
            raise ConnectionError(f"device list refused, {type(err).__name__}") from None
        except (*AUTH_ERRORS, VeSyncRateLimitError):
            raise
        except NETWORK_ERRORS as err:
            # Nothing is known about the purifiers: the last state is held.
            raise ConnectionError(f"device list unreachable, {type(err).__name__}") from None
        if not found:
            raise ConnectionError

    def listed_keys(self) -> set[str]:
        """Every purifier of the last account list, also offline or not supported."""
        return {device_key(device) for device in self.manager.devices.air_purifiers}

    async def refresh(self) -> dict[str, Reading]:
        async with self.lock:
            self._check_cooldown()
            if self._login_due:
                await self.login()
            try:
                await self._read_device_list()
                devices = [
                    d
                    for d in self.manager.devices.air_purifiers
                    if isinstance(d, UnknownPurifier) or is_supported(d)
                ]
                keys = {device_key(d) for d in devices}
                self._admission_tries = {
                    k: v for k, v in self._admission_tries.items() if k in keys
                }
                readings = {}
                for device in devices:
                    valid = False
                    key = device_key(device)
                    admitting = isinstance(device, UnknownPurifier) and not device.admitted
                    if admitting and not self._admission_due(key):
                        continue
                    try:
                        listed = self._list_only_fields(key, device)
                        if listed is not None:
                            self.command_state.reconcile(key, device.state, listed)
                            self._reconcile_mapped(key, device, ("list",))
                            readings[key] = Reading(device, True)
                            continue
                        # Do not use manager.update_all_devices(): it swallows errors.
                        valid = await self._read_status(key, device)
                        if valid:
                            self._last_status[key] = self._clock()
                            # First: until then the old values of the status are shown.
                            self._reconcile_status(key, device)
                            await self._refresh_native_timer(device)
                    except AUTH_ERRORS:
                        raise AuthenticationError from None
                    except VeSyncRateLimitError:
                        raise
                    except NETWORK_ERRORS:
                        pass
                    if valid:
                        self._failing_since.pop(key, None)
                    else:
                        self._last_status.pop(key, None)
                    if admitting:
                        # Never shown before a valid read-only status.
                        if not valid:
                            self._admission_tries[key] = self._clock()
                            continue
                        device.admitted = True
                        self._admission_tries.pop(key, None)
                    held = not valid and self._hold_failed_status(key, device)
                    readings[key] = Reading(device, valid or held, held)
                self.readings = readings
                self.command_state.retain_devices(readings)
                self.written.retain_devices(readings)
                self.mapped_fields = {
                    k: v for k, v in self.mapped_fields.items() if k[0] in readings
                }
                self._backoff = 30
                return readings
            except AUTH_ERRORS:
                raise AuthenticationError from None
            except VeSyncRateLimitError:
                self._rate_limit()
                raise RateLimited("VeSync rate limit reached") from None
            except NETWORK_ERRORS as err:
                raise ConnectionError(type(err).__name__) from None

    async def read_firmware(self, keys) -> dict[str, Firmware]:
        """Firmware versions of these purifiers, by key: one request for all of them.

        It never asks for the credentials: a refused session is left to the next refresh. Nor
        does a limit start the pause of the client, which would take every purifier away: if the
        whole account is limited, the next refresh is told so by itself.
        """
        async with self.lock:
            self._check_cooldown()
            self._check_signed_in()
            by_cid = {}
            for key in keys:
                if key in self.readings:
                    by_cid.setdefault(self.readings[key].device.cid, []).append(key)
            account = Helpers.get_manager_attributes(
                self.manager, ("accountID", "timeZone", "token", "userCountryCode")
            )
            request = RequestFirmwareModel(**account, cidList=list(by_cid))
            try:
                async with asyncio.timeout(FIRMWARE_TIMEOUT):
                    answer, _ = await self.manager.async_call_api(
                        FIRMWARE_ENDPOINT, "post", json_object=request
                    )
            except AUTH_ERRORS:
                self._login_due = True
                raise AuthenticationError from None
            except VeSyncRateLimitError:
                raise RateLimited("firmware request limited") from None
            except NETWORK_ERRORS as err:
                raise ConnectionError(type(err).__name__) from None
        found = parse_firmware(answer)
        self.firmware_answer = describe_answer(answer)
        if found is None:
            raise RequestRefused("firmware request refused")
        return {key: found[cid] for cid, keys in by_cid.items() if cid in found for key in keys}

    def _admission_due(self, key):
        last = self._admission_tries.get(key)
        return (
            self.status_interval is None
            or last is None
            or self._clock() - last >= self.status_interval
        )

    def forget_status(self, key):
        """The next refresh reads the status of this purifier, however recent the last one is."""
        self._last_status.pop(key, None)

    def _list_only_fields(self, key, device):
        """None when the slow status must be read; else the state fields this cycle refreshed.

        The Eleva list covers the cycles between status reads; other models keep
        their last reading, which refreshes no field.
        """
        if self.status_interval is None or key in self.fast_status_keys:
            return None
        previous = self.readings.get(key)
        last = self._last_status.get(key)
        if previous is None or not previous.online or previous.device is not device or last is None:
            return None
        if self._clock() - last >= self.status_interval:
            return None
        if isinstance(device, Eleva300X):
            # Without a usable list snapshot (offline item, failed list) read the status.
            return device.apply_list_snapshot()
        return set()

    async def command(self, key: str, method: str, *args: Any) -> None:
        """Run only adapter-approved methods, requiring explicit success."""
        allowed = {
            "turn_on",
            "turn_off",
            "set_fan_speed",
            "set_mode",
            "toggle_display",
            "toggle_child_lock",
            "toggle_light_detection",
            "set_nightlight_mode",
            "set_native_timer",
            "set_audio_mute",
            "set_fan_angle",
            "set_quiet_period",
            "set_mapped_field",
        }
        if method not in allowed:
            raise CommandError("Unsupported command")
        async with self.lock:
            self._check_cooldown()
            self._check_signed_in()
            reading = self.readings.get(key)
            if (
                reading is not None
                and isinstance(reading.device, UnknownPurifier)
                and method != "set_mapped_field"
            ):
                raise CommandError("Unknown purifiers are read-only")
            if reading is None or not reading.online:
                raise CommandError("Purifier unavailable")
            native = {
                "set_native_timer": ((Eleva300X, LibraryPurifierV2), "timer"),
                "set_audio_mute": (AudioMuteControl, "mute"),
            }.get(method)
            if native and not (
                isinstance(reading.device, native[0])
                and native[1] in reading.device.model.functions
            ):
                raise CommandError("Native control is not supported by this adapter")
            if method == "set_fan_angle" and not (
                isinstance(reading.device, LibraryPurifierV2)
                and "angle" in reading.device.model.functions
            ):
                raise CommandError("Vent angle is not supported by this adapter")
            if method == "set_mapped_field" and not isinstance(reading.device, MappedWrites):
                raise CommandError("Mapping is not supported by this adapter")
            if method == "set_quiet_period":
                if not (
                    isinstance(reading.device, Eleva300X)
                    and "quiet_period" in reading.device.model.functions
                ):
                    raise CommandError("Quiet period is not supported by this adapter")
                args = (*args, self._quiet_status(key, reading.device))
            if method in ("set_mapped_field", "set_quiet_period") and key == self.mapping_key:
                # The session opened while the entity was reading the status.
                raise CommandError("Function mapping is running")
            if method == "set_mapped_field" and not (
                len(args) >= 2
                and isinstance(args[0], dict)
                and isinstance(args[0].get("data"), dict)
            ):
                raise CommandError("Invalid command value")
            if method == "toggle_display" and isinstance(reading.device, Eleva300X):
                if not reading.device.display_allowed(
                    pending=self.command_state.has_pending(key, ("light_detection_switch",))
                ):
                    raise DisplayCommandBlocked("Light detection must be confirmed off")
            self.command_state.restore(key, reading.device.state)
            reading.device.last_response = None  # only answers to this command count
            before = self.manager.writes, self.manager.accepted_writes
            if isinstance(reading.device, LibraryPurifierV2):
                reading.device.refused_function = None
            try:
                async with asyncio.timeout(20):
                    if method in ("set_native_timer", "set_audio_mute", "set_mapped_field") or (
                        method == "set_mode" and isinstance(reading.device, LibraryPurifierV2)
                    ):
                        result = await getattr(reading.device, method)(
                            *args, confirmation_window=self.command_state.confirmation_window
                        )
                    else:
                        result = await getattr(reading.device, method)(*args)
                if result is not True:
                    self._end_wait(key, method, args, reading.device, before)
                    raise _failure(reading.device, "VeSync rejected the command")
                # The status can show a command late.
                self.command_state.acknowledge(
                    key,
                    method,
                    reading.device.state,
                    show_levels=not isinstance(reading.device, (Eleva300X, LibraryPurifierV2)),
                    # The device list shows these of an Eleva within seconds.
                    fast=LISTED_FIELDS if isinstance(reading.device, Eleva300X) else (),
                )
                if method == "set_quiet_period":
                    self._note_quiet_kind(key, args[0])
                if method == "set_mapped_field":
                    mapping = args[0]
                    source, path = mapping.get("source"), mapping.get("path")
                    if isinstance(source, str) and isinstance(path, str) and path:
                        self.note_written(key, self._status_path(mapping), args[1])
                        self.mapped_state(key, source, path).await_confirmation(
                            args[1],
                            self.command_state.confirmation_window,
                            read_field(reading.device, source, path),
                        )
            except ExpiredTokenWrite:  # before AUTH_ERRORS, which includes it
                raise LoginExpired("The VeSync login had expired") from None
            except AUTH_ERRORS:
                raise AuthenticationError from None
            except VeSyncRateLimitError:
                self._rate_limit()
                raise RateLimited("VeSync rate limit reached") from None
            except DisplayInterlockError:
                raise DisplayCommandBlocked("Light detection must be confirmed off") from None
            except SettingsUnknownError:
                raise SettingsUnknown("The settings to send back are unknown") from None
            except TimerActiveError:
                raise TimerActive("An off timer is already set") from None
            except TimerNotFoundError:
                raise TimerNotFound("No single off timer to cancel") from None
            except MuteWaitingError:
                raise MuteWaiting("The last change of mute awaits confirmation") from None
            except PowerRequiredError:
                raise PurifierOff("The purifier must be on") from None
            except MissingTimes:  # before MissingSettings, which includes it
                raise QuietTimesUnknown("The quiet period times are unknown") from None
            except MissingSettings:
                raise SettingsUnknown("The settings to send back are unknown") from None
            except ValueError:
                raise CommandError("Invalid command value") from None
            except NETWORK_ERRORS:
                self._end_wait(key, method, args, reading.device, before)
                if method == "set_mapped_field" and self._status_path(args[0]):
                    # No answer: the setting may have changed.
                    self.note_written(key, self._status_path(args[0]), args[1], certain=False)
                if method == "set_quiet_period":
                    self._note_quiet_kind(key, args[0], certain=False)
                raise _failure(reading.device, "VeSync command failed") from None

    def _end_wait(self, key, method, args, device, before):
        """No answer: the command before this one may be superseded, so it is awaited no more.

        Nothing sent, or a refusal, leaves things as they were, and the wait too; but not a
        refusal that follows an accepted step of the same command. ``before`` counts the
        writes sent and accepted until this command.
        """
        sent, accepted = before
        if self.manager.writes == sent or (
            is_refusal(device.last_response) and self.manager.accepted_writes == accepted
        ):
            return
        self.command_state.abandon(key, method)
        if method == "set_mapped_field":
            state = self.mapped_fields.get((key, args[0].get("path")))
            if state is not None:
                state.abandon()

    def _note_quiet_kind(self, key, option, *, certain=True):
        """Switching off repeats the kind of period, which the status shows minutes later."""
        if option != "off":  # which leaves the kind as it is
            self.note_written(key, QUIET_KIND, int(option == "scheduled"), certain=certain)

    def _quiet_status(self, key, device):
        """The last status as the quiet period command needs it, with the kind just written.

        A kind whose command got no answer is removed: the times are still good.
        """
        status = device.raw_status if isinstance(device.raw_status, dict) else {}
        settings = status.get("quietPeriod")
        settings = dict(settings) if isinstance(settings, dict) else {}
        written = self.written.pending(key).get(QUIET_KIND)
        if written is not None:
            settings["modeIdx"] = written.value if written.certain else None
        return {"quietPeriod": settings}

    @staticmethod
    def _status_path(mapping):
        """Where the status shows a mapped setting (a list field has its own name there)."""
        return mapping.get("path" if mapping.get("source") == "status" else "value_path")

    async def mapping_command(self, key: str, method: str, data: dict) -> CommandResult:
        """One guarded candidate command for a mapping session (never retried, never replayed)."""
        async with self.lock:
            self._check_cooldown()
            self._check_signed_in()
            reading = self.readings.get(key)
            if reading is None or not reading.online:
                raise CommandError("Purifier unavailable")
            if not isinstance(reading.device, MappedWrites):
                raise CommandError("Mapping is not supported by this adapter")
            try:
                async with asyncio.timeout(20):
                    return await reading.device.send_mapping_command(method, data)
            except ExpiredTokenWrite:
                raise LoginExpired("The VeSync login had expired") from None
            except AUTH_ERRORS:
                raise AuthenticationError from None
            except VeSyncRateLimitError:
                self._rate_limit()
                raise RateLimited("VeSync rate limit reached") from None
            except ValueError:
                raise CommandError("Command refused") from None
            except NETWORK_ERRORS:
                # No answer: the command may have landed (never a refusal).
                raise CommandTransportError("VeSync command failed") from None

    async def refresh_device(self, key: str, *, native_timer: bool = True) -> dict[str, Reading]:
        """Read one purifier; Eleva also needs fresh device-list power evidence.

        Without ``native_timer`` the Eleva timer keeps its last reading, so that a failed
        timer read cannot fail a caller that only needs the status. The next periodic read,
        which includes the timer, is then not postponed.
        """
        async with self.lock:
            self._check_cooldown()
            reading = self.readings.get(key)
            if reading is None:
                return dict(self.readings)
            if not self.manager.auth.is_authenticated:
                raise ConnectionError("signed out")
            device = reading.device
            valid = False
            try:
                if isinstance(device, Eleva300X):
                    await self._read_device_list()
                    device = next(
                        (d for d in self.manager.devices.air_purifiers if device_key(d) == key),
                        None,
                    )
                    if device is None:
                        self.readings.pop(key, None)
                        self.command_state.retain_devices(self.readings)
                        return dict(self.readings)
                valid = await self._read_status(key, device)
                if valid:
                    if native_timer or not isinstance(device, Eleva300X):
                        self._last_status[key] = self._clock()
                    self._reconcile_status(key, device)
                    if native_timer:
                        await self._refresh_native_timer(device)
            except AUTH_ERRORS:
                raise AuthenticationError from None
            except VeSyncRateLimitError:
                self._rate_limit()
                raise RateLimited("VeSync rate limit reached") from None
            except NETWORK_ERRORS:
                pass
            if valid:
                self._failing_since.pop(key, None)
            else:
                self._last_status.pop(key, None)  # the next cycle reads the status again
            held = not valid and self._hold_failed_status(key, device)
            self.readings[key] = Reading(device, valid or held, held)
            return dict(self.readings)


def state_value(device: VeSyncPurifier, key: str) -> Any:
    """Read the standardized v3 state, preserving zero and False."""
    return getattr(device.state, key, None)


def on_value(value: Any) -> bool | None:
    if value is None:
        return None
    return value is True or value == DeviceStatus.ON
