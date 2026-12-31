# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Mapping controller: runs one guided function-mapping session inside HA (0.8.0).

The pure state machine (``mapping_session.FunctionRun``) decides every step; this
controller only executes its actions:

- ``ReadFast``/``ReadSlow``: the status of the mapped purifier alone is read every
  30 s cycle (``client.add_fast_status_key``) or at the normal interval again. No
  other purifier is read faster, and no ``getTimerV2`` is read during a session.
- ``SendCommand``: exactly one ``client.mapping_command``; never resent. A
  ``CommandError`` while the purifier is online is a rejection of that candidate; while
  offline it is a failed read (``unavailable``).
- ``Restore``: the existing guarded setters through ``coordinator.async_command``
  (Eleva only; on any other purifier the user puts the fields back in the app).
- ``CreateEntity``: stored in the mapping Store, then the registered mapped platform.
- ``Finish``: recorded in the Store once; the next ticked function waits for the user.

A rate limit or an authentication failure on any read or command ends the session at
once. Starting, running and ending a session saves no option and reloads nothing;
a reload or restart never resumes a run.
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable
from datetime import timedelta
from typing import Any

from homeassistant.components import persistent_notification
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import translation
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.util import dt as dt_util

from .api import (
    AuthenticationError,
    CommandError,
    CommandTransportError,
    ConnectionError,
    LoginExpired,
    RateLimited,
)
from .const import APP_NAME, DOMAIN
from .eleva import Eleva300X
from .localization import effective_language, localized_key
from .mapped import CommandResult
from .mapping_candidates import mapping_record
from .mapping_catalog import (
    CUSTOM_PREFIX,
    CatalogFunction,
    custom_function,
    load_catalog,
    mappable_functions,
)
from .mapping_session import (
    READ_INTERVAL_S,
    TERMINAL,
    USER_WAIT_S,
    VERIFY_S,
    CreateEntity,
    Finish,
    FunctionRun,
    Phase,
    ReadFast,
    ReadSlow,
    Restore,
    SendCommand,
)
from .mapping_store import MappingStore, redacted_put_back
from .unknown import safe_model

_LOGGER = logging.getLogger(__name__)

# Session entities have unique IDs "{key}_mapping_<suffix>".
SESSION_UNIQUE_ID_INFIX = "_mapping_"
LOGIN_EXPIRED = "login_expired"  # session reason and exception key
# Guarded setter per restorable field. Power ON goes first (the others need it on);
# power OFF goes last, because set_mode/set_fan_speed switch an off purifier on.
_RESTORE_ORDER = (
    "powerSwitch",
    "workMode",
    "manualSpeedLevel",
    "screenSwitch",
    "childLockSwitch",
    "lightDetectionSwitch",
    "buzzerSwitch",
)
_TOGGLES = {
    "screenSwitch": "toggle_display",
    "childLockSwitch": "toggle_child_lock",
    "lightDetectionSwitch": "toggle_light_detection",
    "buzzerSwitch": "set_audio_mute",  # 1 = muted
}


def _restore_rank(field: str, value: Any) -> int:
    if field == "powerSwitch" and not value:
        return len(_RESTORE_ORDER)
    return _RESTORE_ORDER.index(field)


def _restore_call(field: str, value: Any) -> tuple[str, tuple]:
    if field == "powerSwitch":
        return ("turn_on" if value else "turn_off"), ()
    if field == "workMode":
        return "set_mode", (value,)
    if field == "manualSpeedLevel":
        return "set_fan_speed", (value,)
    return _TOGGLES[field], (bool(value),)


class MappingController:
    """Owns the mapping session and the single MappingStore of one config entry."""

    def __init__(self, hass, entry, coordinator, clock: Callable[[], float] | None = None):
        self.hass = hass
        self.entry = entry
        self.coordinator = coordinator
        self.client = coordinator.client
        self.store = MappingStore(hass, entry.entry_id)
        # HA time, so freezer-driven tests and the 30 s timer agree.
        self._clock = clock or (lambda: dt_util.utcnow().timestamp())
        self.running = False
        self.device_key: str | None = None
        self.run: FunctionRun | None = None
        self.queue: list[str] = []
        self.function_id: str | None = None
        self.last_phase: Phase | None = None
        self.last_finish: Finish | None = None
        self.last_reason: str | None = None
        self._model: str | None = None  # cloud model code, for the catalog
        self._store_model: str | None = None  # privacy-safe model, for the Store
        self._lock = asyncio.Lock()
        self._closed = False
        self._cancel_tick: Callable[[], None] | None = None
        self._idle_since: float | None = None
        self._session_platforms: dict[str, Callable[[str], None]] = {}
        self._mapped_platforms: dict[str, Callable[[str, str, dict], None]] = {}
        self._shown: tuple | None = None
        self._cancel_requested = False
        self._last_refresh_error: Exception | None = None
        self._unsub_stop: Callable[[], None] | None = None
        self.selected_function: str | None = None  # the session select's choice
        self._texts: dict[str, str] = {}

    @classmethod
    async def async_setup(cls, hass, entry, coordinator) -> MappingController:
        """Load the Store only; a run is never resumed after a reload or restart."""
        controller = cls(hass, entry, coordinator)
        await controller.store.async_load()
        # HA does not unload entries on stop: record the open run there too.
        controller._unsub_stop = hass.bus.async_listen_once(
            EVENT_HOMEASSISTANT_STOP, controller._on_stop
        )
        return controller

    # --- hooks for the platforms --------------------------------------

    def register_session_platform(self, platform: str, add_entities) -> None:
        """``add_entities(device_key)`` adds the platform's session entities at begin."""
        self._session_platforms[platform] = add_entities

    def register_mapped_platform(self, platform: str, add_entities) -> None:
        """``add_entities(device_key, path, mapping)`` adds a confirmed mapped entity."""
        self._mapped_platforms[platform] = add_entities

    # --- state for the session entities -------------------------------------------------

    @property
    def phase(self) -> Phase | None:
        """Phase of the current run, else of the last finished one."""
        return self.run.phase if self.run is not None else self.last_phase

    def status_attributes(self) -> dict[str, Any]:
        run = self.run
        finish = self.last_finish
        candidate = run.candidate if run is not None else None
        return {
            "phase": None if self.phase is None else str(self.phase),
            "function": self.function_id,
            "field": run.field_path if run is not None else None,
            "old": run.old_value if run is not None else None,
            "new": run.new_value if run is not None else None,
            "candidate": None if candidate is None else candidate.method,
            "remaining_s": (
                round(run.remaining_s(self._clock()))
                if run is not None and run.phase not in TERMINAL
                else 0
            ),
            "put_back_in_app": dict(finish.put_back_in_app) if finish is not None else {},
            "reason": finish.message_key if finish is not None else self.last_reason,
            "queue": list(self.queue),
        }

    # --- function labels for the session select ------------------------------------------

    @property
    def language(self) -> str:
        return effective_language(self.entry.options, self.hass.config.language)

    def function_label(self, function_id: str) -> str:
        """Catalog name in the effective language; the user's own label for custom ones."""
        if function_id.startswith(CUSTOM_PREFIX):
            return function_id[len(CUSTOM_PREFIX) :].strip()
        function = load_catalog().get(function_id)
        if function is None:
            return function_id
        return function.names.get(self.language) or function.names["en"]

    def session_function_ids(self) -> list[str]:
        """Ticked functions not yet finished: the one running, then the queued ones."""
        ids = [self.function_id] if self._active() and self.function_id else []
        return ids + [fid for fid in self.queue if fid not in ids]

    def session_function_labels(self) -> dict[str, str]:
        """Label -> function id for the select (two equal labels get a number)."""
        labels: dict[str, str] = {}
        for function_id in self.session_function_ids():
            label = self.function_label(function_id)
            candidate, number = label, 1
            while candidate in labels:
                number += 1
                candidate = f"{label} ({number})"
            labels[candidate] = function_id
        return labels

    def selected_id(self) -> str | None:
        """The select's choice if still offered, else the first function offered."""
        ids = self.session_function_ids()
        if self.selected_function in ids:
            return self.selected_function
        return ids[0] if ids else None

    # --- user actions --------------------------------------------------------------------

    def _refuse(self, key: str, kind=ServiceValidationError) -> HomeAssistantError:
        """A press not possible now; another ``kind`` when it is the cloud that failed."""
        return kind(
            translation_domain=DOMAIN,
            translation_key=localized_key(key, self.entry.options),
        )

    def _raise_if_login_expired(self) -> None:
        """The pressed button's command ended the session: point to the notification."""
        if self.last_reason == LOGIN_EXPIRED:
            raise self._refuse("mapping_login_expired", HomeAssistantError)

    def _resolve(self, function_id: str, model: str) -> CatalogFunction | None:
        if not isinstance(function_id, str):
            return None
        if function_id.startswith(CUSTOM_PREFIX):
            name = function_id[len(CUSTOM_PREFIX) :].strip()
            return custom_function(name) if name else None
        catalog = load_catalog()
        function = catalog.get(function_id)
        if function is None or function not in mappable_functions(catalog, model):
            return None
        return function

    async def async_begin(self, device_key: str, function_ids: list[str]) -> None:
        """Open a session for one purifier; saves no option and reloads nothing."""
        support = self.coordinator.support
        if support is not None and support.active:
            raise self._refuse("mapping_blocked_by_support")
        if self.running or self._closed:
            raise self._refuse("mapping_refused")
        reading = self.client.readings.get(device_key)
        if reading is None:
            raise self._refuse("mapping_refused")
        model = reading.device.device_type
        ids = list(dict.fromkeys(function_ids or []))
        if not ids or any(self._resolve(fid, model) is None for fid in ids):
            raise self._refuse("mapping_refused")
        # Texts first: a failure here leaves no session half-open.
        texts = await self._async_load_texts()
        if self.running or self._closed:  # another start won while the texts loaded
            raise self._refuse("mapping_refused")
        self.running = True
        self.client.mapping_key = device_key
        self._cancel_requested = False
        self.device_key = device_key
        self.queue = ids
        self.run = None
        self.function_id = None
        self.last_phase = self.last_finish = self.last_reason = None
        self.selected_function = None
        self._texts = texts
        self._model = model
        self._store_model = safe_model(reading.device)
        self._idle_since = self._clock()
        self.client.skip_native_timer = True  # no getTimerV2 during the session
        self._cancel_tick = async_track_time_interval(
            self.hass, self._on_tick, timedelta(seconds=READ_INTERVAL_S)
        )
        for add in self._session_platforms.values():
            add(device_key)
        self._changed()

    async def async_start_function(self, function_id: str) -> None:
        """Start observing one ticked function (the user then changes it in the app)."""
        async with self._lock:
            if not self.running or self._active():
                raise self._refuse("mapping_refused")
            if function_id not in self.queue:
                raise self._refuse("mapping_refused")
            # A fresh status, so a change made before Start is not taken as the user's.
            self.client.add_fast_status_key(self.device_key)
            self._last_refresh_error = None
            await self.coordinator.async_refresh()
            error = self._last_refresh_error
            if isinstance(error, RateLimited):
                await self._async_stop(Phase.rate_limited, "rate_limited")
                return
            if isinstance(error, AuthenticationError):
                await self._async_stop(Phase.cancelled, "authentication")
                return
            reading = self.client.readings.get(self.device_key)
            status = getattr(reading.device, "raw_status", None) if reading else None
            if (
                error is not None
                or reading is None
                or not reading.online
                or not isinstance(status, dict)
            ):
                self.client.remove_fast_status_key(self.device_key)
                raise self._refuse("mapping_refused", HomeAssistantError)
            if self.client.has_pending(self.device_key):
                # The status would show that command later, as a side effect of a candidate.
                self.client.remove_fast_status_key(self.device_key)
                raise self._refuse("mapping_command_pending")
            self.queue.remove(function_id)
            self.function_id = function_id
            self.last_finish = None
            function = self._resolve(function_id, self._model)
            now = self._clock()
            self.run = FunctionRun(
                function,
                self._model,
                skip_ids=self.store.skip_ids(self._store_model, function_id),
                dangerous=self.store.dangerous(self._store_model),
                now=now,
            )
            await self._async_guarded(
                self._async_run_event,
                lambda run, at: run.start(at, status, reading.device.raw_list_prop),
            )
            self._changed()

    async def async_consent(self) -> None:
        """One consent: read the status fresh, then try.

        The run waited for the user at the normal interval: the baseline and the parent
        object are taken from a status read now, not from the observation minutes ago.
        """
        async with self._lock:
            if not self.running or not self._active():
                return
            if self.run.phase is Phase.awaiting_consent and self.run.remaining_s(self._clock()) > 0:
                await self._async_guarded(
                    self._async_fresh_event,
                    lambda run, now: run.consent(now),
                    lambda run, now: run.reading(now, None, None),
                )
            else:
                await self._async_guarded(self._async_run_event, lambda run, now: run.consent(now))
            self._changed()
            self._raise_if_login_expired()

    async def _async_fresh_event(self, event, failed) -> None:
        """Read the status, then apply ``event``; ``failed`` instead when it was not read."""
        self.client.add_fast_status_key(self.device_key)
        self._last_refresh_error = None
        await self.coordinator.async_refresh()
        error = self._last_refresh_error
        if isinstance(error, RateLimited):
            await self._async_stop(Phase.rate_limited, "rate_limited")
            return
        if isinstance(error, AuthenticationError):
            await self._async_stop(Phase.cancelled, "authentication")
            return
        if not self.running or not self._active():
            return
        reading = self.client.readings.get(self.device_key)
        status, prop = None, None
        if error is None and reading is not None and reading.online:
            status = getattr(reading.device, "raw_status", None)
            status = status if isinstance(status, dict) else None
            prop = getattr(reading.device, "raw_list_prop", None)
        now = self._clock()
        if status is None:  # nothing is sent
            await self._async_execute(failed(self.run, now))
            return
        actions = self.run.reading(now, status, prop)
        if actions or self.run.phase in TERMINAL:
            await self._async_execute(actions)
            return
        await self._async_execute(event(self.run, now))

    async def async_confirm(self) -> None:
        await self._async_event(lambda run, now: run.confirm(now))

    async def async_reject(self) -> None:
        """Undo the try with the same command, built from a status read now."""
        async with self._lock:
            if not self.running or not self._active():
                return
            if (
                self.run.phase is Phase.awaiting_confirmation
                and self.run.remaining_s(self._clock()) > 0
            ):
                await self._async_guarded(
                    self._async_fresh_event,
                    lambda run, now: run.reject(now),
                    lambda run, now: run.reject(now, fresh=False),
                )
            else:
                await self._async_guarded(self._async_run_event, lambda run, now: run.reject(now))
            self._changed()
            self._raise_if_login_expired()

    async def async_cancel(self) -> None:
        """Stop the session: nothing is sent; the open run is recorded as cancelled."""
        if self.running:
            self._cancel_requested = True  # seen before the next send, even mid-command
        async with self._lock:
            if not self.running:
                return
            if self._active():
                await self._async_execute(self.run.cancel(self._clock()))
            self.last_phase = Phase.cancelled
            await self._async_end()

    async def async_unload(self) -> None:
        """Entry unload: end without sending; failed candidates stay in the Store."""
        if self._unsub_stop is not None:
            self._unsub_stop()
            self._unsub_stop = None
        await self._async_close()

    async def _on_stop(self, _event) -> None:
        self._unsub_stop = None  # a fired listen_once listener is already gone
        await self._async_close()

    async def _async_close(self) -> None:
        self._closed = True
        if not self.running:
            return
        if self._active():
            for action in self.run.cancel(self._clock()):
                if isinstance(action, Finish):
                    await self._async_record(action)
        self.last_phase = Phase.cancelled
        await self._async_end()

    # --- coordinator and timer events ---------------------------------------------------

    def refresh_done(self, error: Exception | None) -> None:
        """Called by the coordinator after every refresh, with its error (or None)."""
        self._last_refresh_error = error
        if not self.running or self._closed:
            return
        self.hass.async_create_task(
            self._async_after_refresh(error), f"{DOMAIN} mapping refresh", eager_start=False
        )

    async def _async_after_refresh(self, error: Exception | None) -> None:
        async with self._lock:
            await self._async_guarded(self._async_handle_refresh, error)

    async def _async_handle_refresh(self, error: Exception | None) -> None:
        if not self.running or self._closed:
            return
        if isinstance(error, RateLimited):
            await self._async_stop(Phase.rate_limited, "rate_limited")
            return
        if isinstance(error, AuthenticationError):
            # The coordinator raised ConfigEntryAuthFailed: HA starts the reauth flow.
            await self._async_stop(Phase.cancelled, "authentication")
            return
        if not self._active():
            return
        reading = self.client.readings.get(self.device_key)
        if error is not None or reading is None or not reading.online:
            status, prop = None, None
        else:
            status = getattr(reading.device, "raw_status", None)
            status = status if isinstance(status, dict) else None
            prop = getattr(reading.device, "raw_list_prop", None)
        await self._async_execute(self.run.reading(self._clock(), status, prop))
        self._changed()

    async def _on_tick(self, _now) -> None:
        async with self._lock:
            await self._async_guarded(self._async_handle_tick)

    async def _async_handle_tick(self) -> None:
        if not self.running or self._closed:
            return
        now = self._clock()
        if self._active():
            await self._async_execute(self.run.tick(now))
        elif self._idle_since is not None and now - self._idle_since >= USER_WAIT_S:
            self.last_phase = Phase.timeout
            self.last_reason = "timeout"
            await self._async_end()
            return
        self._changed()

    # --- execution ----------------------------------------------------------------------

    def _active(self) -> bool:
        return self.run is not None and self.run.phase not in TERMINAL

    async def _async_event(self, event) -> None:
        async with self._lock:
            if not self.running or not self._active():
                return
            await self._async_guarded(self._async_run_event, event)
            self._changed()

    async def _async_run_event(self, event) -> None:
        await self._async_execute(event(self.run, self._clock()))

    async def _async_guarded(self, handler, *args) -> None:
        """Any unexpected error ends the session, so no fast read or timer skip stays set."""
        try:
            await handler(*args)
        except Exception:
            _LOGGER.exception("Function mapping stopped after an unexpected error")
            try:
                await self._async_stop(Phase.cancelled, "error")
            except Exception:  # noqa: BLE001 - the session must still end below
                _LOGGER.debug("Recording the stopped mapping run failed", exc_info=True)
            finally:
                self.last_phase, self.last_reason = Phase.cancelled, "error"
                if self.running:
                    await self._async_end()

    async def _async_stop(self, phase: Phase, reason: str) -> dict[str, Any]:
        """End the session at once (rate limit, authentication); nothing is sent.

        Returns what the user must now set again in the app.
        """
        run = self.run
        put_back: dict[str, Any] = {}
        if self._active():
            now = self._clock()
            actions = run.rate_limited(now) if phase is Phase.rate_limited else run.cancel(now)
            for action in actions:
                if isinstance(action, Finish):
                    put_back = action.put_back_in_app
                    # The caller's login notice already lists what to put back.
                    await self._async_record(action, notify=reason != LOGIN_EXPIRED)
        self.last_phase = phase
        self.last_reason = reason
        await self._async_end()
        return put_back

    async def _async_execute(self, actions: list) -> None:
        pending = list(actions)
        while pending:
            if not self.running or self._closed:
                return
            await self._async_persist_progress()
            action = pending.pop(0)
            if isinstance(action, SendCommand) and self._cancel_requested:
                self.run.not_sent()
                return  # cancel pressed while a command was in flight: send nothing more
            if isinstance(action, ReadFast):
                self.client.add_fast_status_key(self.device_key)
            elif isinstance(action, ReadSlow):
                self.client.remove_fast_status_key(self.device_key)
            elif isinstance(action, SendCommand):
                pending[:0] = await self._async_send(action)
            elif isinstance(action, Restore):
                pending[:0] = await self._async_restore(action)
            elif isinstance(action, CreateEntity):
                self._create_entity(action)
            elif isinstance(action, Finish):
                await self._async_finish(action)

    async def _async_persist_progress(self) -> None:
        """Save failed and dangerous candidates as they occur (a stop may come any time)."""
        run = self.run
        if run is not None and self.store.note_progress(
            self._store_model, self.function_id, run.failed_ids, run.dangerous_methods
        ):
            await self.store.async_save()

    async def _async_send(self, action: SendCommand) -> list:
        candidate = action.candidate
        setting = self.run.sent_setting
        try:
            result = await self.client.mapping_command(
                self.device_key, candidate.method, candidate.data
            )
            if result.accepted and setting is not None:
                # Accepted is not applied: only the status tells mapped entities.
                # The session judges each try within VERIFY_S, before it sends another one.
                window = min(VERIFY_S, self.client.command_state.confirmation_window)
                self.client.note_written(
                    self.device_key, *setting, certain=False, window=window, judged=True
                )
        except RateLimited:
            self._not_sent()
            await self._async_stop(Phase.rate_limited, "rate_limited")
            return []
        except AuthenticationError:
            self._not_sent()
            self.entry.async_start_reauth(self.hass)
            await self._async_stop(Phase.cancelled, "authentication")
            return []
        except LoginExpired:
            # Not carried out, so not a failed candidate. The read renews the session.
            self._not_sent()
            key = self.device_key  # cleared by the stop
            put_back = await self._async_stop(Phase.cancelled, LOGIN_EXPIRED)
            self._notify_login_expired(put_back, key)
            await self.coordinator.async_request_refresh()
            return []
        except (CommandError, ConnectionError) as err:
            if self._closed or not self.running:
                return []
            unanswered = isinstance(err, (CommandTransportError, ConnectionError))
            reading = self.client.readings.get(self.device_key)
            if unanswered or reading is None or not reading.online:
                if not unanswered:
                    self.run.not_sent()  # offline before the send
                if setting is not None:
                    self.client.note_written(self.device_key, *setting, certain=False)
                # No answer, or offline: the command may have landed. Nothing more is
                # sent and the candidate is not failed (unavailable).
                return self.run.reading(self._clock(), None, None)
            # Refused before reaching the cloud (deny list, adapter): a rejection.
            _LOGGER.debug("Mapping candidate %s refused: %s", candidate.method, err)
            result = CommandResult(False, None, None)
        if self._closed or not self.running:
            return []
        return self.run.command_result(self._clock(), result)

    def _not_sent(self) -> None:
        if self.run is not None:  # None when the entry was unloaded meanwhile
            self.run.not_sent()

    async def _async_restore(self, action: Restore) -> list:
        run = self.run
        reading = self.client.readings.get(self.device_key)
        unrestored: dict[str, Any] = {}
        if reading is None or not isinstance(reading.device, Eleva300X):
            unrestored = dict(action.fields)
        else:
            for field in sorted(action.fields, key=lambda f: _restore_rank(f, action.fields[f])):
                method, args = _restore_call(field, action.fields[field])
                try:
                    await self.coordinator.async_command(self.device_key, method, *args)
                except HomeAssistantError as err:
                    cause = err.__context__
                    if isinstance(cause, RateLimited):
                        await self._async_stop(Phase.rate_limited, "rate_limited")
                        return []
                    if isinstance(cause, AuthenticationError):
                        await self._async_stop(Phase.cancelled, "authentication")
                        return []
                    unrestored[field] = action.fields[field]
                else:
                    run.restored(field)
                if self._closed or not self.running:
                    return []
        return self.run.restore_result(self._clock(), not unrestored, unrestored)

    def _create_entity(self, action: CreateEntity) -> None:
        mapping = mapping_record(
            self.function_id, action.source, action.type, action.values, action.candidate
        )
        self.store.add_mapping(self.device_key, action.path, mapping)
        add = self._mapped_platforms.get(action.type)
        if add is not None:
            add(self.device_key, action.path, self.store.mappings_for(self.device_key)[action.path])

    async def _async_record(self, finish: Finish, *, notify: bool = True) -> None:
        if notify and finish.put_back_in_app:
            # However the function ended: a value left changed is never silent.
            suffix = f"put_back_{self.function_id}"
            self._notify(suffix, [], finish.put_back_in_app, self.device_key)
        self.last_finish = finish
        self.last_phase = finish.phase
        self.store.record_run(
            self._store_model, self.function_id, self.run, device_key=self.device_key
        )
        await self.store.async_save()

    async def _async_finish(self, finish: Finish) -> None:
        await self._async_record(finish)
        self.client.remove_fast_status_key(self.device_key)
        self._idle_since = self._clock()
        if finish.phase is Phase.rate_limited:
            self.last_reason = "rate_limited"
            await self._async_end()
        elif not self.queue:
            await self._async_end()

    async def _async_end(self) -> None:
        """Polling back to normal, session entities removed, notification dismissed."""
        if not self.running:
            return
        key = self.device_key
        self.running = False
        self.client.mapping_key = None
        if self._cancel_tick is not None:
            self._cancel_tick()
            self._cancel_tick = None
        if key is not None:
            self.client.remove_fast_status_key(key)
        self.client.skip_native_timer = False
        self.queue = []
        self.run = None
        self._idle_since = None
        if key is not None:
            registry = er.async_get(self.hass)
            prefix = f"{key}{SESSION_UNIQUE_ID_INFIX}"
            for entity in er.async_entries_for_config_entry(registry, self.entry.entry_id):
                if entity.unique_id.startswith(prefix):
                    registry.async_remove(entity.entity_id)
        self.device_key = None
        persistent_notification.async_dismiss(self.hass, self.notification_id)
        self._shown = None
        self.coordinator.async_update_listeners()

    # --- listeners and notification -----------------------------------------------------

    @property
    def notification_id(self) -> str:
        return f"{DOMAIN}_mapping_{self.entry.entry_id}"

    async def _async_load_texts(self) -> dict[str, str]:
        """Sentences for the notifications: sensor states and the stopped-session ones."""
        language = self.hass.config.language
        texts = {}
        for category in ("entity", "exceptions"):
            texts |= await translation.async_get_translations(
                self.hass, language, category, [DOMAIN]
            )
        return texts

    def _notice_text(self, key: str) -> str:
        name = localized_key(f"mapping_notice_{key}", self.entry.options)
        return self._texts.get(f"component.{DOMAIN}.exceptions.{name}.message", key)

    def _status_text(self, phase) -> str:
        key = localized_key("mapping_status", self.entry.options)
        for name in (key, "mapping_status"):
            found = self._texts.get(f"component.{DOMAIN}.entity.sensor.{name}.state.{phase}")
            if found:
                return found
        return str(phase)

    def _notification_title(self) -> str:
        title_key = localized_key("mapping_status", self.entry.options)
        title = self._texts.get(f"component.{DOMAIN}.entity.sensor.{title_key}.name")
        return f"{APP_NAME}: {title}" if title else APP_NAME

    def _notify_login_expired(self, put_back: dict[str, Any], key: str | None = None) -> None:
        notice = [self._notice_text(LOGIN_EXPIRED)]
        self._notify(LOGIN_EXPIRED, notice, put_back, key or self.device_key)

    def _notify(
        self, suffix: str, lines: list[str], put_back: dict[str, Any], key: str | None
    ) -> None:
        """A notification of its own, one per purifier: it outlives the session."""
        title = self._notification_title()
        # Not async_get_device: deprecated, removed in Home Assistant 2027.8.
        devices = dr.async_entries_for_config_entry(dr.async_get(self.hass), self.entry.entry_id)
        device = next((d for d in devices if (DOMAIN, key) in d.identifiers), None)
        if device is not None:
            title = f"{title} ({device.name_by_user or device.name})"
            suffix = f"{suffix}_{device.id}"
        if self.function_id:
            lines.insert(0, self.function_label(self.function_id))
        if put_back:
            values = redacted_put_back(put_back).items()
            lines.append(self._notice_text("put_back"))
            lines.append("\n".join(f"- {path}: {value}" for path, value in values))
        persistent_notification.async_create(
            self.hass,
            "\n\n".join(lines),
            title=title,
            notification_id=f"{self.notification_id}_{suffix}",
        )

    def notification_text(self) -> tuple[str, str]:
        """Localized title and message of the current step."""
        attrs = self.status_attributes()
        phase = self.phase
        title = self._notification_title()
        lines = []
        if self.function_id:
            lines.append(self.function_label(self.function_id))
        if phase is not None:
            lines.append(self._status_text(phase))
        if attrs["field"] is not None and attrs["new"] is not None:
            lines.append(f"{attrs['field']}: {attrs['old']} -> {attrs['new']}")
        return title, "\n\n".join(lines) if lines else title

    def _changed(self) -> None:
        """After every event: notify the entities and update the notification on a change."""
        if not self.running:
            return
        shown = (self.function_id, None if self.phase is None else str(self.phase))
        if shown != self._shown:
            self._shown = shown
            title, message = self.notification_text()
            persistent_notification.async_create(
                self.hass, message, title=title, notification_id=self.notification_id
            )
        self.coordinator.async_update_listeners()
