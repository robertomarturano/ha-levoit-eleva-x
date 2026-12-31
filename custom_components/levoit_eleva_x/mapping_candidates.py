# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Candidate command deduction for guided function mapping (0.8.0).

Pure module: no network, no Home Assistant imports. A candidate is a VeSync
``bypassV2`` method plus a payload for one cloud field. Documented commands from
the catalog come first, then at most ``MAX_DEDUCED`` names deduced from the field
name. Deny-listed methods and fields owned by power, mode, fan level or timer
never produce a candidate.

A payload stores the value placeholder ``VALUE_PLACEHOLDER`` ("<v>") only inside
``Candidate.id``; ``Candidate.data`` carries the value given at deduction time.
For a parent-object candidate (nested field such as
``quietPeriod.quietPeriodSwitch``) ``data`` is a TEMPLATE holding only the target
key; ``build_payload`` rebuilds the parent object from the CURRENT status parent
at write time, so sibling values are never frozen.

Some app requests are flat but always repeat other settings (``setHealthProtect``,
see below). Those candidates list them in ``siblings`` (payload key -> status path);
``build_payload`` refuses to build one without every value of a fresh status.
"""

from __future__ import annotations

import copy
import json
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from .mapping_catalog import (
    BUILTIN_FUNCTIONS,
    CatalogFunction,
    field_for,
    has_table_function,
    load_catalog,
)
from .state_sync import WrittenSetting
from .vesync.models import Model

VALUE_PLACEHOLDER = "<v>"
SIBLING_PLACEHOLDER = "<s>"
# Status path -> device-list field with the same meaning (EU 300X). While they
# differ a change is still travelling and neither can be trusted.
SIBLING_MIRRORS = {"group": "healthProtectMode"}
MAX_DEDUCED = 4
DENY_WORDS: tuple[str, ...] = (
    "delete",
    "del",
    "reset",
    "factory",
    "upgrade",
    "firmware",
    "unbind",
    "timer",
    "schedule",
    "power",
)
_DENY_EXACT = frozenset({"setswitch"})
# Fields owned by power, mode, fan level or timer: never deduced.
OWNED_FIELD_WORDS: tuple[str, ...] = ("power", "fan", "speed", "timer", "work")
_OWNED_FIELDS = frozenset(
    {"workmode", "manualspeedlevel", "fanspeedlevel", "powerswitch", "mode", "level"}
)
_STEM_SUFFIXES = ("Switch", "Mode", "Level", "State", "Status")
_WORD_RE = re.compile(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+")


def _words(name: str) -> list[str]:
    return [w.lower() for w in _WORD_RE.findall(name)]


def is_denied(method: str) -> bool:
    """True when a method name has a deny word (camelCase words) or is setSwitch."""
    if method.lower() in _DENY_EXACT:
        return True
    return any(w in DENY_WORDS for w in _words(method))


def is_owned_field(path: str) -> bool:
    """True for fields owned by power, mode, fan level or timer."""
    for segment in path.split("."):
        if segment.lower() in _OWNED_FIELDS:
            return True
        if any(w in OWNED_FIELD_WORDS or w in DENY_WORDS for w in _words(segment)):
            return True
    return False


@dataclass(frozen=True)
class Candidate:
    method: str
    data: dict
    origin: str  # "documented" | "deduced"
    value_path: str  # path inside data where the value goes
    siblings: tuple[tuple[str, str], ...] = ()  # payload key -> status path

    @property
    def id(self) -> str:
        """Method + value path + payload shape, stable across values and siblings."""
        shape = copy.deepcopy(self.data)
        _set_path(shape, self.value_path, VALUE_PLACEHOLDER)
        shape.update({key: SIBLING_PLACEHOLDER for key, _ in self.siblings})
        return f"{self.method}:{self.value_path}:{json.dumps(shape, sort_keys=True)}"

    @property
    def parent_key(self) -> str | None:
        """Top-level key of a parent-object candidate, else None."""
        head = self.value_path.split(".", 1)[0]
        if "." in self.value_path and isinstance(self.data.get(head), dict):
            return head
        return None


def _set_path(target: dict, path: str, value: Any) -> None:
    keys = path.split(".")
    for key in keys[:-1]:
        target = target.setdefault(key, {})
    target[keys[-1]] = value


def sibling_values(
    siblings: tuple[tuple[str, str], ...],
    status: dict | None,
    prop: dict | None = None,
    written: Mapping[str, WrittenSetting] | None = None,
) -> dict:
    """Values of the sibling settings in a status, by payload key; unusable ones left out.

    ``prop`` is the device-list object of the same cycle. ``written`` holds, by status
    path, the settings just written by us: the list may still show the value before.
    """
    found: dict[str, Any] = {}
    for key, path in siblings:
        value: Any = status
        for part in path.split("."):
            value = value.get(part) if isinstance(value, dict) else None
        mirror = (prop or {}).get(SIBLING_MIRRORS.get(path))
        entry = (written or {}).get(path)
        if mirror is not None and not (entry.explains(mirror) if entry else mirror == value):
            continue  # changed elsewhere, and the status does not show it yet
        if type(value) in (int, str):
            found[key] = value
    return found


def build_payload(
    candidate: Candidate,
    value: Any,
    current_parent: dict | None = None,
    current_siblings: dict | None = None,
) -> dict:
    """Payload to send for a candidate and a value.

    A parent-object candidate rebuilds the parent from ``current_parent`` (the
    parent object of the CURRENT status) and sets only the target key; sibling
    values are never taken from deduction time. Other candidates set the value at
    ``value_path`` in a copy of ``data``; one with ``siblings`` also needs all their
    current values (``sibling_values``).
    """
    missing = [k for k, _ in candidate.siblings if k not in (current_siblings or {})]
    if missing:
        raise ValueError(f"cannot build a {candidate.method} payload without {missing}")
    parent = candidate.parent_key
    if parent is None:
        payload = copy.deepcopy(candidate.data)
        payload.update({key: current_siblings[key] for key, _ in candidate.siblings})
        _set_path(payload, candidate.value_path, value)
        return payload
    if not isinstance(current_parent, dict) or not current_parent:
        raise ValueError(
            f"cannot build a {parent!r} payload without the current {parent!r} object "
            "from the status (a partial object could reset sibling values)"
        )
    base = candidate.value_path.split(".")[-1]
    rebuilt = copy.deepcopy(current_parent)
    rebuilt[base] = value
    return {parent: rebuilt}


def _cap(text: str) -> str:
    return text[:1].upper() + text[1:]


def deduce(path: str, value: Any, current_parent: dict | None = None) -> list[Candidate]:
    """Up to MAX_DEDUCED candidates for a field path, in fixed order."""
    if is_owned_field(path):
        return []
    segments = path.split(".")
    base = segments[-1]
    stem = base
    for suffix in _STEM_SUFFIXES:
        if base.endswith(suffix) and len(base) > len(suffix):
            stem = base[: -len(suffix)]
            break
    parent = segments[-2] if len(segments) > 1 else None
    found: list[Candidate] = []
    found.append(Candidate(f"set{_cap(stem)}", {base: value}, "deduced", base))
    found.append(Candidate(f"set{_cap(base)}", {base: value}, "deduced", base))
    if parent is not None:
        found.append(Candidate(f"set{_cap(parent)}", {base: value}, "deduced", base))
    if len(segments) == 2 and isinstance(current_parent, dict) and current_parent:
        # The parent object is known: the full-parent form goes first, and flat forms
        # under the parent's own method are dropped (a partial object could reset the
        # siblings and get the full-parent setter marked dangerous).
        method = f"set{_cap(parent)}"
        found = [
            Candidate(method, {segments[0]: {base: value}}, "deduced", path),
            *(c for c in found if c.method != method),
        ]
    result: list[Candidate] = []
    seen: set[str] = set()
    for cand in found:
        # Deny-listed methods are dropped in candidates_for and refused again at send
        # time (mapped.py); is_owned_field above checks the field path, not the method.
        if cand.id in seen:
            continue
        seen.add(cand.id)
        result.append(cand)
    return result[:MAX_DEDUCED]  # structural bound: at most 4 are ever produced


def _documented(function: CatalogFunction, path: str, value: Any) -> list[Candidate]:
    base = path.split(".")[-1]
    found: list[Candidate] = []
    for command in function.commands:
        data = copy.deepcopy(command.data)
        key = command.value_key or (path if path in data else base if base in data else None)
        if key is None:
            continue  # payload cannot carry the field value: not drivable
        data[key] = value
        found.append(Candidate(command.method, data, "documented", key, command.siblings))
    return found


def candidates_for(
    function: CatalogFunction,
    model: str,
    path: str,
    value: Any,
    current_parent: dict | None,
    skip_ids: set[str],
    dangerous: set[str],
) -> list[Candidate]:
    """Documented candidates first, then deduced; filtered and de-duplicated."""
    if is_owned_field(path):
        return []
    field = field_for(function, model)
    documented = _documented(function, path, value) if field is not None else []
    # A method known to need its siblings is never tried with a partial flat object.
    complete = {c.method for c in documented if c.siblings}
    deduced = [
        c
        for c in deduce(path, value, current_parent)
        if c.method not in complete or c.parent_key is not None
    ]
    result: list[Candidate] = []
    seen: set[str] = set()
    for cand in [*documented, *deduced]:
        if (
            is_denied(cand.method)
            or cand.method in dangerous
            or cand.id in skip_ids
            or cand.id in seen
        ):
            continue
        seen.add(cand.id)
        result.append(cand)
    return result


def mapping_record(
    function_id: str, source: str, type_: str, values: list, candidate: Candidate
) -> dict:
    """A confirmed mapping as the Store keeps it, under the path of its field."""
    return {
        "function": function_id,
        "source": source,
        "type": type_,
        "values": list(values),
        "method": candidate.method,
        "data": candidate.data,
        "value_path": candidate.value_path,
        "siblings": dict(candidate.siblings),
        "origin": candidate.origin,
        "candidate": candidate.id,
    }


def builtin_mappings(model: Model) -> list[dict]:
    """The catalog functions this model has in the table, each as a mapping already confirmed.

    Same records as in the Store, plus their "path". Confirmed here means known to the app:
    the table says how far each one was tried.
    """
    found = []
    for function_id in BUILTIN_FUNCTIONS:
        if not has_table_function(function_id, model.device_type):
            continue
        function = load_catalog()[function_id]
        field = field_for(function, model.device_type)
        values = [int(value) for value in function.values] or [0, 1]
        candidate = _documented(function, field.path, values[0])[0]
        record = mapping_record(function_id, field.source, function.type, values, candidate)
        found.append({"path": field.path, **record})
    return found
