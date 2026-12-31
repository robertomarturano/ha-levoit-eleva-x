# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Mapping Store: selected functions, failed and dangerous candidates, mappings, log."""

import copy
import json
import secrets
from typing import Any

from homeassistant.helpers.storage import Store

from .const import DOMAIN, VERSION
from .mapping_catalog import load_catalog
from .support_privacy import (
    Pseudonyms,
    clean_path,
    has_field_below_sensitive,
    is_sensitive_path,
    sanitize,
)

MAPPING_STORE_VERSION = 1
LOG_CAP = 500
LOG_FORMAT = "levoit_mapping_log"
# "message_key" would be redacted by the privacy layer (the word "key" names credentials).
_RENAMED_LOG_KEYS = {"message_key": "reason"}
# Entry keys holding cloud values of the entry's field path. "data" is a command payload,
# whose keys need not name the field. "put_back_in_app" carries its own paths.
_PATH_VALUE_KEYS = ("old", "new", "value", "values", "data")
_REDACTED = "<redacted:key>"
# Entry keys holding lists of field paths.
_PATH_LIST_KEYS = ("changed", "other_changed", "ignored", "fields")


def _catalog_methods() -> set[str]:
    """Method names that are ours, so never built from user data."""
    return {c.method for function in load_catalog().values() for c in function.commands}


def mapping_store_key(entry_id: str) -> str:
    return f"{DOMAIN}.mapping.{entry_id}"


async def async_remove_mapping_store(hass, entry_id: str) -> None:
    """Delete the stored mapping data of a removed config entry."""
    await Store(
        hass, MAPPING_STORE_VERSION, mapping_store_key(entry_id), private=True
    ).async_remove()


def _json_default(value: Any) -> Any:
    if isinstance(value, (set, frozenset)):
        return sorted(value, key=str)
    return str(value)


def _plain(entry: dict) -> dict:
    """JSON-safe copy of a log entry (sets become sorted lists)."""
    return json.loads(json.dumps(entry, default=_json_default))


def _report_entries(entries: list[dict], truncated: bool):
    """Sanitized copies; every value of a sensitive field path is replaced.

    Entries stored by 0.8.x name the path only in "observed": it holds for the rest of
    that run. In a truncated log an entry may have lost it, so its values are dropped.
    """
    run_path = None
    for entry in entries:
        kind = entry.get("kind")
        if kind == "start":
            run_path = None
        elif kind == "observed":
            run_path = entry.get("path")
        path = entry.get("path", run_path)
        clean = sanitize({_RENAMED_LOG_KEYS.get(k, k): v for k, v in entry.items()})
        lost = path is None and truncated
        if is_sensitive_path(path) or lost:
            clean.update({k: _REDACTED for k in _PATH_VALUE_KEYS if k in clean})
        # A deduced command is named after the last field of its path.
        hidden = lost or has_field_below_sensitive(path)
        if hidden and "method" in clean and entry["method"] not in _catalog_methods():
            clean["method"] = _REDACTED
        _clean_paths(entry, clean)
        yield clean


def _clean_paths(entry: dict, clean: dict) -> None:
    """Write every field path of the entry into its sanitized copy (see clean_path)."""
    if isinstance(entry.get("path"), str):
        clean["path"] = clean_path(entry["path"])
    for key in _PATH_LIST_KEYS:
        paths = entry.get(key)
        if isinstance(paths, list) and all(isinstance(p, str) for p in paths):
            clean[key] = [clean_path(p) for p in paths]
    put_back = entry.get("put_back_in_app")
    if isinstance(put_back, dict):
        out: dict = {}
        # Same order as the raw keys, which sanitizing may have renamed.
        for raw, value in zip(put_back, clean["put_back_in_app"].values()):
            name = candidate = clean_path(raw)
            index = 0
            while candidate in out:  # two redacted names must not merge
                index += 1
                candidate = f"{name}-{index}"
            out[candidate] = _REDACTED if is_sensitive_path(raw) else value
        clean["put_back_in_app"] = out


def redacted_put_back(put_back: dict) -> dict:
    """Field paths and values to set again in the app, redacted as in the log report."""
    entry = {"put_back_in_app": put_back}
    clean = sanitize(entry)
    _clean_paths(entry, clean)
    return clean["put_back_in_app"]


class MappingStore:
    """Per-entry persistent mapping data; the running session is never stored."""

    def __init__(self, hass, entry_id: str) -> None:
        self._store = Store(hass, MAPPING_STORE_VERSION, mapping_store_key(entry_id), private=True)
        self._data = self._empty()
        self._pseudonyms = Pseudonyms(secrets.token_bytes(32))

    @staticmethod
    def _empty() -> dict:
        return {
            "selected": {},
            "custom_names": {},
            "mappings": {},
            "failed": {},
            "dangerous": {},
            "log": [],
            "dropped_log": 0,
        }

    async def async_load(self) -> None:
        stored = await self._store.async_load()
        data = self._empty()
        if isinstance(stored, dict):
            for key in data:
                if key in stored and isinstance(stored[key], type(data[key])):
                    data[key] = stored[key]
            state = stored.get("pseudonyms")
            if isinstance(state, dict):
                try:
                    self._pseudonyms = Pseudonyms.from_state(state)
                except KeyError, ValueError, TypeError:
                    pass
        self._data = data

    async def async_save(self) -> None:
        await self._store.async_save(
            dict(copy.deepcopy(self._data), pseudonyms=self._pseudonyms.export_state())
        )

    def selected(self, model: str) -> list[str]:
        return list(self._data["selected"].get(model, []))

    def custom_names(self) -> dict[str, str]:
        return dict(self._data["custom_names"])

    def set_selected(self, model: str, ids: list[str], custom_names: dict[str, str]) -> None:
        self._data["selected"][model] = list(ids)
        self._data["custom_names"].update(custom_names)

    def mappings_for(self, device_key: str) -> dict:
        return copy.deepcopy(self._data["mappings"].get(device_key, {}))

    def add_mapping(self, device_key: str, path: str, mapping: dict) -> None:
        self._data["mappings"].setdefault(device_key, {})[path] = copy.deepcopy(mapping)

    def skip_ids(self, model: str, function_id: str) -> set[str]:
        return set(self._data["failed"].get(model, {}).get(function_id, []))

    def dangerous(self, model: str) -> set[str]:
        return set(self._data["dangerous"].get(model, []))

    def reset_failed(self, model: str, function_id: str) -> None:
        """Forget the failed candidates of one function; dangerous methods stay."""
        self._data["failed"].get(model, {}).pop(function_id, None)

    def note_progress(
        self, model: str, function_id: str, failed_ids: set[str], dangerous: set[str]
    ) -> bool:
        """Keep failed and dangerous candidates as they occur; True when something was new."""
        failed = self._data["failed"].setdefault(model, {}).setdefault(function_id, [])
        known = self._data["dangerous"].setdefault(model, [])
        new_failed = set(failed_ids) - set(failed)
        new_dangerous = set(dangerous) - set(known)
        failed[:] = sorted(set(failed) | new_failed)
        known[:] = sorted(set(known) | new_dangerous)
        return bool(new_failed or new_dangerous)

    def record_run(self, model: str, function_id: str, run, device_key: str | None = None) -> None:
        """Keep what a finished run learned: failed and dangerous candidates and its log."""
        failed = self._data["failed"].setdefault(model, {}).setdefault(function_id, [])
        failed[:] = sorted(set(failed) | set(run.failed_ids))
        dangerous = self._data["dangerous"].setdefault(model, [])
        dangerous[:] = sorted(set(dangerous) | set(run.dangerous_methods))
        log = self._data["log"]
        for entry in run.log_entries:
            stored = {"model": model, "function": function_id, **_plain(entry)}
            if device_key is not None:
                stored["device"] = self._pseudonyms.label(device_key)
            log.append(stored)
        overflow = len(log) - LOG_CAP
        if overflow > 0:
            del log[:overflow]
            self._data["dropped_log"] += overflow

    def log_event(
        self,
        device_key: str,
        model: str,
        function_id: str,
        kind: str,
        *,
        once: bool = False,
        **fields: Any,
    ) -> bool:
        """Append one entry outside a run (a mapped entity that failed later); True if added.

        ``once`` skips it when the same kind and path were already logged for the function.
        """
        log = self._data["log"]
        if once and any(
            e.get("kind") == kind
            and e.get("function") == function_id
            and e.get("model") == model
            and e.get("path") == fields.get("path")
            for e in log
        ):
            return False
        log.append(
            {
                "model": model,
                "function": function_id,
                "kind": kind,
                "device": self._pseudonyms.label(device_key),
                **_plain(fields),
            }
        )
        overflow = len(log) - LOG_CAP
        if overflow > 0:
            del log[:overflow]
            self._data["dropped_log"] += overflow
        return True

    def log_report(self, model: str | None) -> dict:
        """The downloadable log: every entry sanitized on its own (depth from the entry)."""
        chosen = [e for e in self._data["log"] if model is None or e.get("model") == model]
        entries = list(_report_entries(chosen, self._data["dropped_log"] > 0))
        return {
            "format": LOG_FORMAT,
            "version": 1,
            "integration_version": VERSION,
            "dropped_log": self._data["dropped_log"],
            "entries": entries,
        }
