# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Mapping state machine for guided function mapping (0.8.0).

Pure module: no Home Assistant import, no network, no clock. Every event method
receives ``now`` (seconds, any monotonic origin) and returns the actions the
controller must execute, in order. The controller never decides anything on its
own: it reads when told (``ReadFast``/``ReadSlow``), sends exactly the command in
``SendCommand``, restores the fields in ``Restore`` with the existing guarded
setters, creates the entity in ``CreateEntity`` and stops at ``Finish``.

Rules:

- One function per run, one consent, candidates in a row, never two commands in
  flight, no candidate ever retried.
- Observation up to ``OBSERVE_S``; verification up to ``VERIFY_S`` per command the
  cloud accepts; at most ``MAX_ACCEPTED`` accepted commands; rejected commands
  cost no verification time. Limits are inclusive: ``elapsed >= limit`` ends.
- Each try moves the field away from its current value, normally back to the
  value seen before the observation.
- Side effect (another non-drift field changed after a command): the method is
  marked dangerous, restorable fields are restored, the others are reported to
  the user, the function ends ``not_mappable``.
- A failed or offline read during the run ends the function ``unavailable``;
  the candidate is neither failed nor dangerous and nothing is resent.
- A custom function or a model without a catalog field never maps a field owned
  by power, mode, fan level, timer or a function supported natively on the model,
  nor a field whose path is sensitive.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from .mapped import CommandResult
from .mapping_candidates import (
    Candidate,
    build_payload,
    candidates_for,
    is_owned_field,
    sibling_values,
)
from .mapping_catalog import CatalogFunction, field_for, is_native, load_catalog
from .support_privacy import is_sensitive_path

READ_INTERVAL_S = 30
OBSERVE_S = 300
VERIFY_S = 300
MAX_ACCEPTED = 3
USER_WAIT_S = 600
# Worst case of one function: the observation, one
# verification per accepted command and one verification of each wrong-function
# restore that may follow it. Shown in the request-limit warning, never hand-typed.
MAX_FUNCTION_S = OBSERVE_S + MAX_ACCEPTED * VERIFY_S + MAX_ACCEPTED * VERIFY_S
MAX_FUNCTION_MINUTES = -(-MAX_FUNCTION_S // 60)  # rounded up

DRIFT_FIELDS = frozenset(
    {
        "PM1",
        "PM25",
        "PM10",
        "AQI",
        "AQLevel",
        "fanSpeedLevel",
        "filterLifePercent",
        "carbonFilterLifePercent",
        "timerRemain",
        "environmentLightState",
        "screenState",
        "wifiRssi",
        "efficientModeTimeRemain",
        # Observed moving by themselves on the EU 300X:
        "totalCleanAir",
        "filterRemainDay",
        "preFilterLifePercent",
        "errorCode",
        "errorCodes",
        "sensorInfos",
        "connectionStatus",
        "BTMac",
    }
)

# Cloud field -> client method the controller uses to put it back.
RESTORABLE = {
    "powerSwitch": "turn_on/turn_off",
    "workMode": "set_mode",
    "manualSpeedLevel": "set_fan_speed",
    "screenSwitch": "toggle_display",
    "childLockSwitch": "toggle_child_lock",
    "lightDetectionSwitch": "toggle_light_detection",
    "buzzerSwitch": "set_audio_mute",
}


class Phase(StrEnum):
    observing = "observing"
    awaiting_consent = "awaiting_consent"
    trying = "trying"
    verifying = "verifying"
    awaiting_confirmation = "awaiting_confirmation"
    restoring = "restoring"
    mapped = "mapped"
    not_mappable = "not_mappable"
    unavailable = "unavailable"
    cancelled = "cancelled"
    rate_limited = "rate_limited"
    timeout = "timeout"


TERMINAL = frozenset(
    {
        Phase.mapped,
        Phase.not_mappable,
        Phase.unavailable,
        Phase.cancelled,
        Phase.rate_limited,
        Phase.timeout,
    }
)


@dataclass(frozen=True)
class ReadFast:
    """Read the status every READ_INTERVAL_S (observing, verifying)."""


@dataclass(frozen=True)
class ReadSlow:
    """Read at the normal interval (waiting for the user)."""


@dataclass(frozen=True)
class SendCommand:
    """Send exactly this command once. ``candidate.data`` is the built payload."""

    candidate: Candidate


@dataclass(frozen=True)
class Restore:
    """Put back these RESTORABLE fields with the guarded setters, then call
    ``FunctionRun.restore_result``."""

    fields: dict[str, Any]


@dataclass(frozen=True)
class CreateEntity:
    """Create the mapped entity. ``candidate`` is the template (stable id; parent
    payloads are rebuilt from the current status at write time)."""

    path: str
    source: str  # "status" | "list"
    type: str  # "switch" | "select"
    values: list
    candidate: Candidate


@dataclass(frozen=True)
class Finish:
    """The function ends. ``put_back_in_app``: field -> value the user must set
    again in the app (nothing could restore it)."""

    phase: Phase
    message_key: str
    put_back_in_app: dict[str, Any]


Action = ReadFast | ReadSlow | SendCommand | Restore | CreateEntity | Finish
FieldKey = tuple[str, str]  # (source, dotted path)

# Restore kinds while in Phase.restoring.
_SIDE_EFFECT = "side_effect"
_WRONG_FUNCTION = "wrong_function"


def _flatten(source: str, value: Any, prefix: str = "") -> dict[FieldKey, Any]:
    flat: dict[FieldKey, Any] = {}
    if not isinstance(value, dict):
        return flat
    for key, item in value.items():
        path = f"{prefix}{key}"
        if isinstance(item, dict) and item:
            flat.update(_flatten(source, item, f"{path}."))
        else:
            flat[(source, path)] = item
    return flat


def _leaf(path: str) -> str:
    return path.rsplit(".", 1)[-1]


def _is_drift(path: str) -> bool:
    return _leaf(path) in DRIFT_FIELDS


def _native_paths(model: str) -> frozenset[str]:
    """Paths of the functions the model already has as entities, with their mirrors."""
    paths: set[str] = set()
    for function in load_catalog().values():
        if is_native(function, model):
            field = field_for(function, model)
            if field is not None:
                paths.update((field.path, *field.also_changes))
    return frozenset(paths)


def _forbidden_for_generic(path: str, model: str) -> bool:
    """Fields a custom function or an unknown model must never map."""
    return (
        is_owned_field(path)
        or is_sensitive_path(path)
        or path.split(".", 1)[0] in RESTORABLE
        or _leaf(path) in RESTORABLE
        or path in _native_paths(model)
    )


def _changed(before: dict[FieldKey, Any], after: dict[FieldKey, Any]) -> list[FieldKey]:
    """Non-drift, non-list fields present in both readings whose value differs, sorted.

    List values (``sensorInfos``, ``errorCodes``, ``supportTrendType``) are measurement
    or capability containers: never a user change, never a side effect.
    """
    return sorted(
        key
        for key, value in after.items()
        if key in before
        and before[key] != value
        and not _is_drift(key[1])
        and not isinstance(value, list)
        and not isinstance(before[key], list)
    )


class FunctionRun:
    """One function's mapping run."""

    def __init__(
        self,
        function: CatalogFunction,
        model: str,
        *,
        skip_ids: set[str],
        dangerous: set[str],
        now: float,
    ) -> None:
        self._function = function
        self._model = model
        self._skip_ids = set(skip_ids)
        self._dangerous_in = set(dangerous)
        self._t0 = now
        self._field = field_for(function, model)
        self._phase = Phase.observing
        self._source: str | None = None
        self._path: str | None = None
        self._old: Any = None
        self._new: Any = None
        self._start_snapshot: dict[FieldKey, Any] = {}
        self._latest: dict[FieldKey, Any] = {}
        self._latest_status: dict = {}
        self._latest_prop: dict | None = None
        self._pre_send: dict[FieldKey, Any] = {}
        self._queue: list[Candidate] = []
        self._candidate: Candidate | None = None
        self._sent: Candidate | None = None
        self._target: Any = None
        self._accepted = 0
        self._in_flight = False
        self._phase_start = now
        self._attempt: dict | None = None
        self._restore_kind: str | None = None
        self._restore_value: Any = None
        self._put_back: dict[str, Any] = {}
        self._pending_restore: dict[str, Any] = {}
        self._accepted_at = now
        self._log: list[dict] = []
        self._failed: set[str] = set()
        self._dangerous: set[str] = set()

    # --- read-only properties ---------------------------------------------------

    @property
    def phase(self) -> Phase:
        return self._phase

    @property
    def field_path(self) -> str | None:
        return self._path

    @property
    def old_value(self) -> Any:
        return self._old

    @property
    def new_value(self) -> Any:
        return self._new

    @property
    def candidate(self) -> Candidate | None:
        """Template of the candidate being tried (its id is stable)."""
        return self._candidate

    @property
    def log_entries(self) -> list[dict]:
        return self._log

    @property
    def failed_ids(self) -> set[str]:
        return self._failed

    @property
    def dangerous_methods(self) -> set[str]:
        return self._dangerous

    def remaining_s(self, now: float) -> float:
        """Seconds left in the current phase's limit (0 when none applies)."""
        limit = {
            Phase.observing: OBSERVE_S,
            Phase.verifying: VERIFY_S,
            Phase.awaiting_consent: USER_WAIT_S,
            Phase.awaiting_confirmation: USER_WAIT_S,
        }.get(self._phase)
        if limit is None and self._phase is Phase.restoring:
            limit = VERIFY_S if self._restore_kind == _WRONG_FUNCTION else None
        if limit is None:
            return 0
        return max(0, limit - (now - self._phase_start))

    # --- helpers ----------------------------------------------------------------

    def _entry(self, now: float, kind: str, **extra: Any) -> dict:
        entry = {"kind": kind, "t": now - self._t0, "phase": str(self._phase), **extra}
        self._log.append(entry)
        return entry

    def _enter(self, phase: Phase, now: float) -> None:
        self._phase = phase
        self._phase_start = now

    def _finish(
        self, now: float, phase: Phase, key: str, put_back: dict[str, Any] | None = None
    ) -> list[Action]:
        self._enter(phase, now)
        put_back = dict(put_back or {})
        self._entry(now, "finish", message_key=key, put_back_in_app=put_back)
        return [Finish(phase, key, put_back)]

    def _absorb(self, status: dict, prop: dict | None) -> dict[FieldKey, Any]:
        """New snapshot: status replaces, list fields kept when the list was not read."""
        snapshot = {k: v for k, v in self._latest.items() if k[0] == "list"}
        if prop is not None:
            snapshot = _flatten("list", prop)
            self._latest_prop = prop
        snapshot.update(_flatten("status", status))
        self._latest = snapshot
        self._latest_status = status
        return snapshot

    def _current(self) -> Any:
        return self._latest.get((self._source, self._path))

    def _excluded_paths(self) -> set[str]:
        paths = {self._path}
        if self._field is not None:
            paths.update(self._field.also_changes)
        return paths

    def _expired(self, now: float, limit: float) -> bool:
        return now - self._phase_start >= limit

    # --- events -----------------------------------------------------------------

    def start(self, now: float, status: dict, prop: dict | None) -> list[Action]:
        self._latest = {}
        self._start_snapshot = dict(self._absorb(status, prop))
        self._enter(Phase.observing, now)
        self._entry(now, "start", function=self._function.id, model=self._model)
        return [ReadFast()]

    def reading(self, now: float, status: dict | None, prop: dict | None) -> list[Action]:
        if self._phase in TERMINAL:
            return []
        if status is None:
            if self._phase is Phase.restoring and self._restore_kind == _SIDE_EFFECT:
                self._entry(now, "reading", online=False)
                return []  # waiting for restore_result; the outcome decides
            self._entry(now, "reading", online=False)
            return self._finish(now, Phase.unavailable, "unavailable", self._open_put_back())
        snapshot = self._absorb(status, prop)
        if self._phase is Phase.observing:
            return self._observe(now, snapshot)
        if self._phase is Phase.verifying:
            return self._verify(now, snapshot)
        if (
            self._phase is Phase.awaiting_confirmation
            and now - self._accepted_at <= VERIFY_S
            and (side := self._side_fields(snapshot))
        ):
            return self._side_effect(now, side)
        if (
            self._phase is Phase.restoring
            and self._restore_kind == _WRONG_FUNCTION
            and not self._in_flight
        ):
            self._entry(now, "reading", path=self._path, value=self._current())
            if self._current() == self._restore_value:
                return self._next(now)
            return self.tick(now)
        self._entry(now, "reading")
        return []

    def _observe(self, now: float, snapshot: dict[FieldKey, Any]) -> list[Action]:
        changed = _changed(self._start_snapshot, snapshot)
        if self._field is not None:
            key = (self._field.source, self._field.path)
            chosen = key if key in changed else None
            others = [k for k in changed if k != key]
            ignored: list[FieldKey] = []
        else:
            mappable = [k for k in changed if not _forbidden_for_generic(k[1], self._model)]
            ignored = [k for k in changed if k not in mappable]
            chosen = mappable[0] if mappable else None
            others = mappable[1:]
        if chosen is None:
            self._entry(now, "reading", changed=[k[1] for k in changed])
            if self._expired(now, OBSERVE_S):
                return self._finish(now, Phase.not_mappable, "no_change")
            return []
        self._source, self._path = chosen
        self._old = self._start_snapshot[chosen]
        self._new = snapshot[chosen]
        self._enter(Phase.awaiting_consent, now)
        self._entry(
            now,
            "observed",
            source=self._source,
            path=self._path,
            old=self._old,
            new=self._new,
            other_changed=[k[1] for k in others],
            ignored=[k[1] for k in ignored],
        )
        return [ReadSlow()]

    def consent(self, now: float) -> list[Action]:
        if self._phase is not Phase.awaiting_consent:
            return []
        if self._expired(now, USER_WAIT_S):
            return self._finish(now, Phase.timeout, "timeout")
        self._entry(now, "consent")
        self._queue = candidates_for(
            self._function,
            self._model,
            self._path,
            self._old,
            self._parent(),
            self._skip_ids,
            self._dangerous_in,
        )
        if not self._queue:
            return self._finish(now, Phase.not_mappable, "no_candidates")
        return self._next(now)

    def _parent(self) -> dict | None:
        head = self._path.split(".", 1)[0] if self._path and "." in self._path else None
        if head is None:
            return None
        source = self._latest_status if self._source == "status" else None
        parent = source.get(head) if isinstance(source, dict) else None
        return parent if isinstance(parent, dict) else None

    def _payload(self, template: Candidate, value: Any) -> dict:
        """Payload rebuilt from the latest status; ValueError when a needed part is missing."""
        siblings = sibling_values(template.siblings, self._latest_status, self._latest_prop)
        return build_payload(template, value, self._parent(), siblings)

    def _next(self, now: float) -> list[Action]:
        """Send the next sendable candidate, or end."""
        self._restore_kind = None
        while self._queue:
            if self._accepted >= MAX_ACCEPTED:
                return self._finish(now, Phase.not_mappable, "budget_exhausted")
            template = self._queue.pop(0)
            if template.id in self._failed or template.id in self._skip_ids:
                continue
            current = self._current()
            target = self._old if current != self._old else self._new
            try:
                payload = self._payload(template, target)
            except ValueError as err:
                self._entry(now, "skipped", method=template.method, reason=str(err))
                continue
            self._candidate = template
            self._sent = Candidate(template.method, payload, template.origin, template.value_path)
            self._target = target
            self._pre_send = dict(self._latest)
            self._enter(Phase.trying, now)
            self._in_flight = True
            return [SendCommand(self._sent)]
        return self._finish(now, Phase.not_mappable, "candidates_exhausted")

    def command_result(self, now: float, result: CommandResult) -> list[Action]:
        if not self._in_flight or self._phase in TERMINAL:
            return []
        self._in_flight = False
        if self._phase is Phase.restoring and self._restore_kind == _WRONG_FUNCTION:
            return self._restore_command_result(now, result)
        if self._phase is not Phase.trying:
            return []
        self._attempt = self._entry(
            now,
            "attempt",
            path=self._path,
            method=self._sent.method,
            data=self._sent.data,
            origin=self._sent.origin,
            accepted=result.accepted,
            outer_code=result.outer_code,
            inner_code=result.inner_code,
            effect_after_s=None,
        )
        if not result.accepted:
            self._failed.add(self._candidate.id)
            return self._next(now)
        self._accepted += 1
        self._accepted_at = now
        self._enter(Phase.verifying, now)
        return [ReadFast()]

    def _side_fields(self, snapshot: dict[FieldKey, Any]) -> list[FieldKey]:
        excluded = self._excluded_paths()
        return [k for k in _changed(self._pre_send, snapshot) if k[1] not in excluded]

    def _verify(self, now: float, snapshot: dict[FieldKey, Any]) -> list[Action]:
        side = self._side_fields(snapshot)
        if side:
            return self._side_effect(now, side)
        value = snapshot.get((self._source, self._path))
        before = self._pre_send.get((self._source, self._path))
        if value == self._target and before != self._target:
            self._attempt["effect_after_s"] = now - self._phase_start
            self._enter(Phase.awaiting_confirmation, now)
            self._entry(now, "effect", path=self._path, value=value)
            return [ReadSlow()]
        self._entry(now, "reading")
        return self._no_effect_if_expired(now)

    def _no_effect_if_expired(self, now: float) -> list[Action]:
        if not self._expired(now, VERIFY_S):
            return []
        self._failed.add(self._candidate.id)
        self._entry(now, "no_effect", method=self._candidate.method)
        return self._next(now)

    def _side_effect(self, now: float, side: list[FieldKey]) -> list[Action]:
        self._dangerous.add(self._candidate.method)
        restore: dict[str, Any] = {}
        put_back: dict[str, Any] = {}
        for key in side:
            value = self._pre_send[key]
            if key[1] in RESTORABLE:
                restore.setdefault(key[1], value)
            else:
                put_back.setdefault(key[1], value)
        mapped_key = (self._source, self._path)
        if self._latest.get(mapped_key) != self._pre_send.get(mapped_key):
            # The dangerous command also moved the mapped field: the user puts it back.
            put_back.setdefault(self._path, self._pre_send.get(mapped_key))
        self._entry(
            now,
            "side_effect",
            method=self._candidate.method,
            fields=[k[1] for k in side],
        )
        if not restore:
            return self._finish(now, Phase.not_mappable, "side_effect", put_back)
        self._put_back = put_back
        self._pending_restore = restore
        self._restore_kind = _SIDE_EFFECT
        self._enter(Phase.restoring, now)
        return [Restore(fields=restore)]

    def restore_result(self, now: float, ok: bool, unrestored: dict[str, Any]) -> list[Action]:
        """Outcome of a ``Restore`` (side effect) or of the wrong-function restore."""
        if self._phase is not Phase.restoring:
            return []
        if self._restore_kind == _WRONG_FUNCTION:
            if not self._in_flight:
                return []  # already answered by command_result: a duplicate
            self._in_flight = False
            if ok:
                self._entry(now, "restore", ok=True)
                self._phase_start = now
                return [ReadFast()]
            put_back = dict(unrestored) or {self._path: self._restore_value}
            self._entry(now, "restore", ok=False)
            return self._finish(now, Phase.not_mappable, "restore_failed", put_back)
        self._entry(now, "restore", ok=ok)
        put_back = dict(self._put_back)
        if not ok:
            put_back.update(unrestored)
        return self._finish(now, Phase.not_mappable, "side_effect", put_back)

    def _restore_command_result(self, now: float, result: CommandResult) -> list[Action]:
        self._entry(
            now,
            "restore_attempt",
            path=self._path,
            method=self._sent.method,
            data=self._sent.data,
            accepted=result.accepted,
            outer_code=result.outer_code,
            inner_code=result.inner_code,
        )
        if result.accepted:
            self._phase_start = now
            return [ReadFast()]
        return self._finish(
            now, Phase.not_mappable, "restore_failed", {self._path: self._restore_value}
        )

    def confirm(self, now: float) -> list[Action]:
        if self._phase is not Phase.awaiting_confirmation:
            return []
        if self._expired(now, USER_WAIT_S):
            return self._finish(now, Phase.timeout, "timeout", self._open_put_back())
        self._entry(now, "confirm")
        entity = CreateEntity(
            path=self._path,
            source=self._source,
            type=self._entity_type(),
            values=self._entity_values(),
            candidate=self._candidate,
        )
        return [entity, *self._finish(now, Phase.mapped, "mapped")]

    def _entity_type(self) -> str:
        if self._field is not None:
            return self._function.type
        return "switch" if {self._old, self._new} <= {0, 1} else "select"

    def _entity_values(self) -> list:
        if self._entity_type() == "switch" and {self._old, self._new} <= {0, 1}:
            return [0, 1]
        if self._field is not None and self._function.values:
            keys = list(self._function.values)
            if isinstance(self._old, int) and all(k.lstrip("-").isdigit() for k in keys):
                return [int(k) for k in keys]
            return keys
        return [self._old, self._new]

    @property
    def sent_setting(self) -> tuple[str, Any] | None:
        """Status path and value of the last command built for the mapped field."""
        if self._sent is None or self._path is None:
            return None
        value: Any = self._sent.data
        for part in self._sent.value_path.split("."):
            value = value.get(part) if isinstance(value, dict) else None
        return (self._path if self._source == "status" else self._sent.value_path), value

    def reject(self, now: float, fresh: bool = True) -> list[Action]:
        """User answered "not the right function": restore once with the same command.

        Without a ``fresh`` status nothing is sent (the command could carry old settings) and
        the user puts the value back in the app.
        """
        if self._phase is not Phase.awaiting_confirmation:
            return []
        if self._expired(now, USER_WAIT_S):
            return self._finish(now, Phase.timeout, "timeout", self._open_put_back())
        self._entry(now, "reject", method=self._candidate.method)
        self._failed.add(self._candidate.id)
        value = self._pre_send.get((self._source, self._path))
        if not fresh:
            return self._finish(now, Phase.not_mappable, "restore_failed", {self._path: value})
        try:
            payload = self._payload(self._candidate, value)
        except ValueError:
            return self._finish(now, Phase.not_mappable, "restore_failed", {self._path: value})
        self._sent = Candidate(
            self._candidate.method, payload, self._candidate.origin, self._candidate.value_path
        )
        self._restore_value = value
        self._restore_kind = _WRONG_FUNCTION
        self._enter(Phase.restoring, now)
        self._in_flight = True
        return [SendCommand(self._sent)]

    def not_sent(self) -> None:
        """The try just asked for never reached the purifier: nothing to put back."""
        if self._phase is Phase.trying:
            self._in_flight = False

    def restored(self, field: str) -> None:
        """One field of a running ``Restore`` is back: no longer to be listed."""
        self._pending_restore.pop(field, None)

    def _open_put_back(self) -> dict[str, Any]:
        """What the user must put back if the run stops now.

        A sent try that nothing undid counts: with its outcome unknown, or accepted and not
        yet shown by the status.
        """
        mapped = (self._source, self._path)
        sent = self._phase is Phase.verifying or (self._phase is Phase.trying and self._in_flight)
        if sent or (
            self._phase is Phase.awaiting_confirmation
            and self._latest.get(mapped) != self._pre_send.get(mapped)
        ):
            return {self._path: self._pre_send.get(mapped)}
        if self._phase is not Phase.restoring:
            return {}
        if self._restore_kind == _WRONG_FUNCTION:
            return {self._path: self._restore_value}
        return {**self._put_back, **self._pending_restore}

    def cancel(self, now: float) -> list[Action]:
        if self._phase in TERMINAL:
            return []
        return self._finish(now, Phase.cancelled, "cancelled", self._open_put_back())

    def rate_limited(self, now: float) -> list[Action]:
        if self._phase in TERMINAL:
            return []
        return self._finish(now, Phase.rate_limited, "rate_limited", self._open_put_back())

    def tick(self, now: float) -> list[Action]:
        """Time passes: apply the inclusive limit of the current phase."""
        phase = self._phase
        if phase is Phase.observing and self._expired(now, OBSERVE_S):
            return self._finish(now, Phase.not_mappable, "no_change")
        if phase in (Phase.awaiting_consent, Phase.awaiting_confirmation) and self._expired(
            now, USER_WAIT_S
        ):
            return self._finish(now, Phase.timeout, "timeout", self._open_put_back())
        if phase is Phase.verifying:
            return self._no_effect_if_expired(now)
        if (
            phase is Phase.restoring
            and self._restore_kind == _WRONG_FUNCTION
            and not self._in_flight
            and self._expired(now, VERIFY_S)
        ):
            return self._finish(
                now, Phase.not_mappable, "restore_failed", {self._path: self._restore_value}
            )
        return []
