# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Once a day, ask VeSync whether the purifiers have a newer firmware. Only a notice."""

from dataclasses import dataclass, field
from datetime import datetime, timedelta

from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_call_later
from homeassistant.util import dt as dt_util

from .api import AuthenticationError, ConnectionError, LoginExpired, RateLimited, RequestRefused
from .const import DOMAIN
from .unknown import UnknownPurifier
from .vesync.firmware import ENDPOINT, Firmware

__all__ = ["DATA_FIRMWARE", "ENDPOINT", "FirmwareCheck", "firmware_id"]
DATA_FIRMWARE = f"{DOMAIN}_firmware"
FIRST_CHECK = timedelta(minutes=5)  # not among everything else that starts
CHECK_INTERVAL = timedelta(hours=24)
RETRY_INTERVAL = timedelta(hours=1)  # when nothing was asked: every purifier offline


def firmware_id(key):
    return f"{key}_firmware"


@dataclass
class _Kept:
    """Found again by a reload, so that saving an option does not ask VeSync once more."""

    versions: dict[str, Firmware] = field(default_factory=dict)
    outcome: str | None = None
    answer: dict | None = None  # how much was in the last answer
    checked: datetime | None = None  # last request that had an answer or an error


class FirmwareCheck:
    """The versions of the purifiers of one entry, and the timer that reads them."""

    def __init__(self, hass, entry, coordinator):
        self.hass = hass
        self.entry = entry
        self.coordinator = coordinator
        self._kept = hass.data.setdefault(DATA_FIRMWARE, {}).setdefault(entry.entry_id, _Kept())
        self._cancel = None

    @callback
    def async_start(self):
        delay = FIRST_CHECK
        if self._kept.checked is not None:
            delay = max(delay, self._kept.checked + CHECK_INTERVAL - dt_util.utcnow())
        self._schedule(delay)
        self.entry.async_on_unload(self._stop)

    @property
    def versions(self):
        return self._kept.versions

    @property
    def outcome(self):
        return self._kept.outcome

    @property
    def answer(self):
        return self._kept.answer

    @property
    def last(self):
        return self._kept.checked

    @callback
    def _stop(self):
        if self._cancel is not None:
            self._cancel()
            self._cancel = None

    @callback
    def _schedule(self, delay):
        self._cancel = async_call_later(self.hass, delay, self._due)

    @callback
    def _due(self, _now):
        # Also if the check below is stopped halfway: the entry stops it when it is unloaded.
        self._schedule(RETRY_INTERVAL)
        self.entry.async_create_background_task(self.hass, self._run(), f"{DOMAIN} firmware")

    async def _run(self):
        await self.async_check()
        if self._cancel is not None and self.outcome != "nothing_to_ask":
            self._stop()
            self._schedule(CHECK_INTERVAL)

    def _wanted(self):
        """Purifiers online whose entity the user has not disabled."""
        registry = er.async_get(self.hass)
        for key, reading in (self.coordinator.data or {}).items():
            if not reading.online or isinstance(reading.device, UnknownPurifier):
                continue
            entity_id = registry.async_get_entity_id("update", DOMAIN, firmware_id(key))
            if entity_id is None or registry.async_get(entity_id).disabled_by is None:
                yield key

    async def async_check(self):
        """A failure keeps the versions known; the next day it is asked again."""
        if not (keys := list(self._wanted())):
            self._kept.outcome = "nothing_to_ask"
            return
        try:
            found = await self.coordinator.client.read_firmware(keys)
        except RateLimited:
            self._kept.outcome = "rate_limited"
        except AuthenticationError, LoginExpired:
            self._kept.outcome = "signed_out"
        except RequestRefused:
            self._kept.outcome = "refused"
            self._kept.answer = self.coordinator.client.firmware_answer
        except ConnectionError:
            self._kept.outcome = "failed"
        else:
            self._kept.outcome = "read" if found else "no_versions"
            self._kept.answer = self.coordinator.client.firmware_answer
            self._kept.versions.update(found)
            self.coordinator.async_update_listeners()
        self._kept.checked = dt_util.utcnow()
