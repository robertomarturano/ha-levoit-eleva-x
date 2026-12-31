# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Support mode controller: activation, fast polling, automatic switch-off, persistence."""

import logging
import secrets
import time
from datetime import timedelta

from homeassistant.helpers.event import async_track_point_in_utc_time
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    CONF_DISCOVERY_MODE,
    CONF_SUPPORT_DURATION,
    CONF_SUPPORT_DURATION_MINUTES,
    CONF_SUPPORT_MODE,
    CONF_SUPPORT_UNTIL,
    DEFAULT_SUPPORT_MINUTES,
    DOMAIN,
    MAX_SUPPORT_MINUTES,
    MIN_SUPPORT_MINUTES,
    SUPPORT_INTERVAL,
    SUPPORT_STORE_VERSION,
)
from .support_privacy import Pseudonyms
from .support_session import SupportSession

SAVE_DELAY = 30
_LOGGER = logging.getLogger(__name__)


def _support_store(hass, entry_id):
    return Store(hass, SUPPORT_STORE_VERSION, f"{DOMAIN}.support.{entry_id}", private=True)


async def async_remove_support_store(hass, entry_id):
    """Delete the stored support session of a removed config entry."""
    await _support_store(hass, entry_id).async_remove()


def support_duration_minutes(options):
    """Saved switch-off delay in minutes, always 60-240.

    Reads minutes if saved, else the older saved hours times 60, else 60. Reading never
    writes the options (a write would reload the entry); the next owner save stores minutes.
    """
    minutes = options.get(CONF_SUPPORT_DURATION_MINUTES)
    if minutes is None and options.get(CONF_SUPPORT_DURATION) is not None:
        minutes = options[CONF_SUPPORT_DURATION] * 60
    if minutes is None:
        minutes = DEFAULT_SUPPORT_MINUTES
    return max(MIN_SUPPORT_MINUTES, min(MAX_SUPPORT_MINUTES, int(minutes)))


def support_deadline(options):
    """Return the switch-off time of an enabled support or discovery mode, or None."""
    if not (options.get(CONF_SUPPORT_MODE) or options.get(CONF_DISCOVERY_MODE)):
        return None
    until = dt_util.parse_datetime(str(options.get(CONF_SUPPORT_UNTIL, "")))
    if until is None:
        return None
    if until.tzinfo is None:
        until = until.replace(tzinfo=dt_util.UTC)
    return until


def support_active(options):
    """Activation rule: support or discovery enabled and the deadline has not passed."""
    until = support_deadline(options)
    return until is not None and dt_util.utcnow() < until


def discovery_active(options):
    """Discovery flag set and the shared deadline has not passed."""
    return bool(options.get(CONF_DISCOVERY_MODE)) and support_active(options)


class SupportController:
    """Owns the support session of one config entry; sends no command of its own."""

    def __init__(self, hass, entry, coordinator):
        self.hass = hass
        self.entry = entry
        self.coordinator = coordinator
        self._manager = coordinator.client.manager
        self._store = _support_store(hass, entry.entry_id)
        self._session = None
        self._active = False
        self._cancel_timer = None
        self._remove_listener = None
        self.marker_choice = {}

    @classmethod
    async def async_setup(cls, hass, entry, coordinator):
        controller = cls(hass, entry, coordinator)
        await controller._async_start()
        return controller

    @property
    def active(self):
        return self._active

    @property
    def discovery(self):
        return self._active and discovery_active(self.entry.options)

    def record_marker(self, key, change):
        """Open a discovery marker for a purifier; local only, sends no command."""
        if not self.discovery or self._session is None:
            return False
        self._session.record_marker(time.time(), key, change)
        return True

    def report(self):
        return None if self._session is None else self._session.report()

    def _until(self):
        return support_deadline(self.entry.options)

    def _data(self):
        return {"session": None if self._session is None else self._session.to_state()}

    async def _async_load_session(self):
        """Return the stored session, or None when absent, unreadable or unsupported."""
        try:
            stored = await self._store.async_load()
            state = stored.get("session") if isinstance(stored, dict) else None
            if not state:
                return None
            session = SupportSession.from_state(state)
            session.report()  # every stored field must still render
            float(session.until)
        except Exception:  # noqa: BLE001
            _LOGGER.warning("Stored support session is unreadable; starting without it")
            return None
        return session

    async def _async_start(self):
        session = await self._async_load_session()
        now = time.time()
        until = self._until()
        if until is not None and now < until.timestamp():
            if (
                session is not None
                and session.ended is None
                and abs(session.until - until.timestamp()) < 1
            ):
                self._session = session
                wanted = "discovery" if discovery_active(self.entry.options) else "support"
                if session.mode != wanted:
                    session.set_mode(now, wanted)
            else:
                if session is not None and session.ended is None:
                    session.close(now, "user")
                self._session = SupportSession(
                    now, until.timestamp(), Pseudonyms(secrets.token_bytes(32))
                )
                if discovery_active(self.entry.options):
                    self._session.mode = "discovery"
            self._activate(until)
            await self._store.async_save(self._data())
            return
        self._session = session
        if session is not None and session.ended is None:
            session.close(now, "expired" if session.until <= now else "user")
            await self._store.async_save(self._data())

    def _activate(self, until):
        self._active = True
        auth = getattr(self._manager, "auth", None)
        self._session.record_region(getattr(auth, "current_region", None))
        self._manager.support_session = self._session
        self.coordinator.apply_polling(support=True)
        self.coordinator.update_interval = timedelta(seconds=SUPPORT_INTERVAL)
        self._reschedule()
        self._cancel_timer = async_track_point_in_utc_time(self.hass, self._expire, until)
        self._remove_listener = self.coordinator.async_add_listener(self._after_refresh)

    def _reschedule(self):
        # Apply the new interval now instead of after the next already-scheduled refresh.
        # _schedule_refresh replaces the interval timer and leaves a debounced command
        # refresh pending; without listeners HA schedules on the first one added.
        if self.coordinator._listeners:
            self.coordinator._schedule_refresh()

    def _after_refresh(self):
        if self._active:
            self._store.async_delay_save(self._data, SAVE_DELAY)

    async def _expire(self, _now):
        self._cancel_timer = None
        await self._async_close("expired")
        self.marker_choice.clear()
        self.coordinator.apply_polling(support=False)
        self._reschedule()
        self.coordinator.async_update_listeners()  # marker entities become unavailable

    async def _async_close(self, reason):
        self._teardown_hook()
        if self._session is not None and self._session.ended is None:
            self._session.close(time.time(), reason)
        await self._store.async_save(self._data())

    def _teardown_hook(self):
        self._active = False
        self._manager.support_session = None
        getattr(self._manager, "_support_subs", {}).clear()
        if self._cancel_timer is not None:
            self._cancel_timer()
            self._cancel_timer = None
        if self._remove_listener is not None:
            self._remove_listener()
            self._remove_listener = None

    async def async_unload(self):
        """Stop recording and keep the open session in the Store for a resume."""
        was_active = self._active
        self._teardown_hook()
        if was_active:
            await self._store.async_save(self._data())
