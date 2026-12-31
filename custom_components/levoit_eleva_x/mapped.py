# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Guarded write path for guided function mapping (0.8.0).

The only way a mapping session sends a candidate command and mapped entities write:
one ``bypassV2`` call, never replayed after re-authentication, never for a denied
method, classified like the native timer path. Must not import ``eleva`` (circular).
"""

from __future__ import annotations

import copy
import time
from contextvars import ContextVar
from dataclasses import dataclass
from typing import Any

from aiohttp import ClientError
from pyvesync.utils.errors import (
    ErrorTypes,
    VeSyncLoginError,
    VeSyncRateLimitError,
    VeSyncServerError,
    VeSyncTokenError,
)
from pyvesync.utils.helpers import Helpers

from .mapping_candidates import Candidate, build_payload, is_denied
from .state_sync import AwaitedValues, next_outcome

# True only while a mapping/mapped write is in flight: the manager then refuses to replay
# a token-rejected request, and unknown purifiers let the method through.
MAPPING_WRITE: ContextVar[bool] = ContextVar("mapping_write", default=False)


@dataclass(frozen=True)
class CommandResult:
    accepted: bool
    outer_code: int | None
    inner_code: int | None


def _code(container: Any) -> int | None:
    code = container.get("code") if isinstance(container, dict) else None
    return code if type(code) is int else None


def _set_path(target: dict, path: Any, value: Any) -> None:
    if not isinstance(path, str) or not path:
        raise ValueError("Mapping has no value path")
    keys = path.split(".")
    if not all(keys):
        raise ValueError("Mapping value path is malformed")
    for key in keys[:-1]:
        target = target.setdefault(key, {})
        if not isinstance(target, dict):
            raise ValueError("Mapping value path crosses a non-object field")
    target[keys[-1]] = value


class MappedWrites:
    """Mixin for purifier adapters: guarded single-shot writes."""

    __slots__ = ()

    async def send_mapping_command(self, method: str, data: dict) -> CommandResult:
        """Send one command; auth and rate-limit answers raise, others are returned."""
        if is_denied(method):
            raise ValueError("Method is on the deny list")
        token = MAPPING_WRITE.set(True)
        try:
            response = await self.call_bypassv2_api(method, data)
        except VeSyncServerError as err:
            if isinstance(err.__cause__, (ClientError, TimeoutError)):
                raise  # pyvesync 3.6 wraps a lost answer: the command may have landed
            return CommandResult(False, None, None)
        finally:
            MAPPING_WRITE.reset(token)
        if not isinstance(response, dict):
            return CommandResult(False, None, None)
        outer = _code(response)
        result = response.get("result")
        inner = _code(result)
        kind = Helpers.parse_error_code(response).error_type
        if kind == ErrorTypes.AUTHENTICATION:
            raise VeSyncLoginError("Mapping command authentication failed")
        if kind == ErrorTypes.TOKEN_ERROR:
            raise VeSyncTokenError("Mapping command authentication failed")
        if kind == ErrorTypes.RATE_LIMIT:
            raise VeSyncRateLimitError()
        accepted = outer == 0 and inner == 0
        if not accepted:
            self.last_response = Helpers.parse_error_code(response)  # as pyvesync does
        return CommandResult(accepted, outer, inner)

    async def set_mapped_field(
        self, mapping: dict, value: Any, confirmation_window: float | None = None
    ) -> bool:
        """Write ``value`` through a stored mapping; True only when the cloud accepted it.

        ``confirmation_window`` is accepted so the client can pass it like for other
        commands; the client owns the confirmation (``MappedFieldState``). A parent-object
        mapping rebuilds the parent from ``mapping["current_parent"]`` (the CURRENT status
        parent, set by the entity); without it nothing is sent. The same holds for
        ``mapping["siblings"]`` and their current values in ``mapping["current_siblings"]``.
        """
        if not isinstance(mapping, dict) or not isinstance(mapping.get("data"), dict):
            raise ValueError("Mapping data must be an object")
        method = mapping.get("method")
        if not isinstance(method, str) or not method:
            raise ValueError("Mapping has no method")
        value_path = mapping.get("value_path")
        _set_path(copy.deepcopy(mapping["data"]), value_path, None)  # validates the path
        siblings = mapping.get("siblings") or {}
        if not isinstance(siblings, dict):
            raise ValueError("Mapping siblings must be an object")
        candidate = Candidate(
            method, mapping["data"], "stored", value_path, tuple(sorted(siblings.items()))
        )
        payload = build_payload(
            candidate, value, mapping.get("current_parent"), mapping.get("current_siblings")
        )
        return (await self.send_mapping_command(method, payload)).accepted


class MappedFieldState:
    """Observed-only read-back of one mapped field, like ``NativeAudioState``.

    An acknowledgement never becomes the value: it only holds the expected value until the
    cloud shows it or the confirmation window ends.
    """

    def __init__(self, source: str, path: str, clock=time.monotonic) -> None:
        self.source = source
        self.path = path
        self.clock = clock
        self.pending = False
        self.expected: Any = None
        self.deadline = 0.0
        self.result = "none"
        self._awaited: AwaitedValues | None = None
        self.unconfirmed: int | None = None  # number of a command that never showed up

    def await_confirmation(self, value: Any, window: float, shown: Any = None) -> None:
        """``shown`` is the last value read from the cloud."""
        if self.pending and self._awaited is not None:
            self._awaited.add(value)
        else:
            self._awaited = AwaitedValues(value, shown)
        self.expected = value
        self.pending = True
        self.deadline = self.clock() + window
        self.result = "pending"
        self.unconfirmed = None

    def abandon(self) -> None:
        """A newer command got no answer: which of the two values will show is not known."""
        if self.pending:
            self.pending = False
            self.result = "unknown"

    def observe(self, raw: Any) -> None:
        """Reconcile with a fresh read of the field (None = missing from the status)."""
        if self.unconfirmed and raw is not None and raw == self.expected:
            self.unconfirmed = None  # late, but it arrived
            self.result = "confirmed"
        if not self.pending or self._awaited is None:
            return
        shown = self._awaited.observe(raw)
        if shown or self.clock() >= self.deadline:
            self.pending = False
            confirmed = shown or (raw is not None and raw == self.expected)
            self.result = "confirmed" if confirmed else "not_confirmed"
            if not confirmed:
                self.unconfirmed = next_outcome()

    def shown(self, raw: Any) -> Any:
        """The value to display: the expected one only inside the window, else the read."""
        if self.pending and self.clock() < self.deadline:
            return self.expected
        return raw
