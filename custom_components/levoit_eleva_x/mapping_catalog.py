# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Function catalog for guided function mapping (0.8.0).

The catalog is a versioned JSON data file next to this module. It is read once
at import time (imports run in the executor, never inside the event loop) and
cached; ``load_catalog`` returns the cached dictionary.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .vesync.models import get_model

CUSTOM_PREFIX = "custom:"
_LANGS = frozenset({"en", "it", "es", "fr", "de", "nl", "pt"})
_TYPES = frozenset({"switch", "select", "time"})
_SOURCES = frozenset({"status", "list"})
# Catalog id -> model-table function, for the functions that have an entity of ours.
_TABLE_FUNCTIONS = {
    "display": "display",
    "display_lock": "child_lock",
    "light_detection": "light_detection",
    "audio": "mute",
    "auto_profile": "auto_profile",
    "adaptive_start": "adaptive_start",
    "dynamic_manual": "dynamic_manual",
    "dynamic_sleep": "dynamic_sleep",
    "ring_brightness": "light_ring",
    "quiet_period": "quiet_period",
}
# Of these, the ones set up like a mapping the user confirmed (mapping_candidates).
BUILTIN_FUNCTIONS = (
    "auto_profile",
    "adaptive_start",
    "dynamic_manual",
    "dynamic_sleep",
    "ring_brightness",
)
# And the ones with an entity of their own, whose rules a mapping would bypass.
_FIXED_FUNCTIONS = ("display", "display_lock", "light_detection", "audio")
FAMILY_PREFIX = "family:"
_CATALOG_PATH = Path(__file__).with_name("mapping_catalog.json")


@dataclass(frozen=True)
class CatalogCommand:
    method: str
    data: dict
    source: str
    # Key of ``data`` that carries the value; None when it is the field's own name.
    value_key: str | None = None
    # Payload key -> status path of the settings the request must repeat unchanged.
    siblings: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class CatalogField:
    source: str  # "status" | "list"
    path: str
    also_changes: tuple[str, ...] = ()


@dataclass(frozen=True)
class CatalogFunction:
    id: str
    names: dict[str, str]
    translated: frozenset[str]
    type: str  # "switch" | "select" | "time"
    values: dict[str, dict[str, str]] = field(default_factory=dict)
    options: dict[str, str] = field(default_factory=dict)  # raw value -> choice, if not itself
    fields: dict[str, CatalogField] = field(default_factory=dict)
    commands: tuple[CatalogCommand, ...] = ()
    not_mappable_on: frozenset[str] = frozenset()
    notes: str = ""


def _require(condition: bool, function_id: str, message: str) -> None:
    if not condition:
        raise ValueError(f"mapping catalog function {function_id!r}: {message}")


def _parse_function(raw: Any) -> CatalogFunction:
    function_id = raw.get("id") if isinstance(raw, dict) else None
    _require(isinstance(function_id, str) and bool(function_id), str(function_id), "id missing")
    names = raw.get("names")
    _require(
        isinstance(names, dict)
        and set(names) == _LANGS
        and all(isinstance(v, str) and v for v in names.values()),
        function_id,
        "names must cover the seven languages",
    )
    translated = raw.get("translated")
    _require(
        isinstance(translated, list) and set(translated) <= _LANGS - {"en"},
        function_id,
        "translated must list languages other than en",
    )
    ftype = raw.get("type")
    _require(ftype in _TYPES, function_id, f"type {ftype!r} is not one of {sorted(_TYPES)}")
    values = raw.get("values", {})
    _require(
        isinstance(values, dict)
        and all(
            isinstance(v, dict) and set(v) == _LANGS and all(isinstance(t, str) for t in v.values())
            for v in values.values()
        ),
        function_id,
        "values must map raw value to labels in the seven languages",
    )
    options = raw.get("options", {})
    _require(
        isinstance(options, dict)
        and set(options) <= set(values)
        and all(isinstance(o, str) and o for o in options.values())
        and len(set(options.values())) == len(options),
        function_id,
        "options must give a different name to raw values listed in values",
    )
    fields: dict[str, CatalogField] = {}
    raw_fields = raw.get("fields", {})
    _require(isinstance(raw_fields, dict), function_id, "fields must be an object")
    for model, item in raw_fields.items():
        _require(
            isinstance(item, dict)
            and item.get("source") in _SOURCES
            and isinstance(item.get("path"), str)
            and bool(item["path"])
            and isinstance(item.get("also_changes", []), list),
            function_id,
            f"invalid field for {model!r}",
        )
        fields[model] = CatalogField(
            item["source"], item["path"], tuple(item.get("also_changes", []))
        )
    commands: list[CatalogCommand] = []
    raw_commands = raw.get("commands", [])
    _require(isinstance(raw_commands, list), function_id, "commands must be a list")
    for item in raw_commands:
        _require(
            isinstance(item, dict)
            and isinstance(item.get("method"), str)
            and bool(item["method"])
            and isinstance(item.get("data"), dict)
            and isinstance(item.get("source"), str)
            and bool(item["source"]),
            function_id,
            "every command needs method, data and a source string",
        )
        value_key = item.get("value_key")
        _require(
            value_key is None or (isinstance(value_key, str) and value_key in item["data"]),
            function_id,
            "value_key must be a key of the command data",
        )
        siblings = item.get("siblings", {})
        _require(
            isinstance(siblings, dict)
            and all(isinstance(p, str) and p for p in siblings.values())
            and not set(siblings) & set(item["data"]),
            function_id,
            "siblings must map other payload keys to status paths",
        )
        commands.append(
            CatalogCommand(
                item["method"],
                dict(item["data"]),
                item["source"],
                value_key,
                tuple(sorted(siblings.items())),
            )
        )
    not_mappable = raw.get("not_mappable_on", [])
    _require(
        isinstance(not_mappable, list) and all(isinstance(m, str) for m in not_mappable),
        function_id,
        "not_mappable_on must be a list of model codes",
    )
    notes = raw.get("notes", "")
    _require(isinstance(notes, str), function_id, "notes must be text")
    return CatalogFunction(
        id=function_id,
        names=dict(names),
        translated=frozenset(translated),
        type=ftype,
        values={k: dict(v) for k, v in values.items()},
        options=dict(options),
        fields=fields,
        commands=tuple(commands),
        not_mappable_on=frozenset(not_mappable),
        notes=notes,
    )


def _parse(data: Any) -> dict[str, CatalogFunction]:
    """Validate the decoded catalog and return its functions by id."""
    if (
        not isinstance(data, dict)
        or data.get("version") != 1
        or not isinstance(data.get("functions"), list)
    ):
        raise ValueError("mapping catalog: expected an object with version 1 and a functions list")
    catalog: dict[str, CatalogFunction] = {}
    for raw in data["functions"]:
        function = _parse_function(raw)
        _require(function.id not in catalog, function.id, "duplicate id")
        catalog[function.id] = function
    return catalog


# Loaded at import time: imports run in the executor, so no blocking I/O ever
# happens inside the Home Assistant event loop.
_CATALOG: dict[str, CatalogFunction] = _parse(json.loads(_CATALOG_PATH.read_text(encoding="utf-8")))


def load_catalog() -> dict[str, CatalogFunction]:
    """Return the cached function catalog."""
    return _CATALOG


def is_native(function: CatalogFunction, model: str) -> bool:
    """Whether the integration already has this function on a model code.

    By the catalog, or because the model table gives the model our entity for it.
    """
    if "*" in function.not_mappable_on or model in function.not_mappable_on:
        return True
    return has_table_function(function.id, model)


def mappable_functions(catalog: dict[str, CatalogFunction], model: str) -> list[CatalogFunction]:
    """Functions the guided flow may offer for a model code."""
    return [f for f in catalog.values() if not is_native(f, model)]


def field_for(function: CatalogFunction, model: str) -> CatalogField | None:
    """Field of a function on a model: exact type first, then "family:<name>", then "*"."""
    row = get_model(model)
    family = function.fields.get(f"{FAMILY_PREFIX}{row.family}") if row is not None else None
    return function.fields.get(model) or family or function.fields.get("*")


def table_function(function_id: str) -> str | None:
    """Name in the model table of a catalog function that is one of our entities."""
    return _TABLE_FUNCTIONS.get(function_id)


def has_table_function(function_id: str, model: str) -> bool:
    """Whether the model table gives this model our entity for a catalog function."""
    row = get_model(model)
    return row is not None and _TABLE_FUNCTIONS.get(function_id) in row.functions


def function_key(function_id: str) -> str:
    """Translation key of a mapped function; ``display`` is already the switch of our own."""
    return "mapped_display" if function_id == "display" else function_id


def has_fixed_entity(function_id: str, path: str, model: str) -> bool:
    """Whether a mapping writes what display, child lock, light detection or mute writes."""
    for fixed in _FIXED_FUNCTIONS:
        if has_table_function(fixed, model):
            field = field_for(_CATALOG[fixed], model)
            if fixed == function_id or (field is not None and field.path == path):
                return True
    return False


def custom_function(name: str) -> CatalogFunction:
    """User-named function: no field, no commands, type decided at observation."""
    label = name.strip()
    return CatalogFunction(
        id=f"{CUSTOM_PREFIX}{label}",
        names={lang: label for lang in _LANGS},
        translated=frozenset(),
        type="switch",
        notes="User-named function.",
    )
