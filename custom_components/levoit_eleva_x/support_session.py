# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""In-memory recorder for support mode: requests, snapshots, changes, lag."""

from collections import deque
from datetime import UTC, datetime

from .const import MARKER_CHANGES
from .support_privacy import MAX_DEPTH, Pseudonyms, sanitize

_IGNORED_TARGETS = {"switchIdx", "levelIdx", "levelType", "id", "startAct", "total"}
_SOURCES = ("list", "status")
MAX_CHANGES = 2000
MAX_COMMANDS = 500
MAX_MARKERS = 20
MAX_MARKER_DIFFS = 100
MARKER_WINDOW_S = 300


def _iso(t):
    return datetime.fromtimestamp(t, UTC).isoformat()


def _scalars(snapshot):
    return {k: v for k, v in snapshot.items() if not isinstance(v, dict | list)}


def _flatten(value, prefix="", depth=0, out=None):
    """Flatten nested dicts to dotted paths; lists and deep values stay leaves."""
    if out is None:
        out = {}
    for key, item in value.items():
        path = f"{prefix}{key}"
        if isinstance(item, dict) and depth < MAX_DEPTH:
            _flatten(item, f"{path}.", depth + 1, out)
        else:
            out[path] = item
    return out


class SupportSession:
    """One support-mode recording session."""

    def __init__(self, started, until, pseudonyms, max_events=2000):
        self.started = started
        self.until = until
        self.pseudonyms = pseudonyms
        self.max_events = max_events
        self.ended = None
        self.end_reason = None
        self.mode = "support"
        self.region = None
        self.dropped = 0
        self.events = deque(maxlen=max_events)
        self.devices = {}  # label -> {"model", "config_module", "firmware"}
        self.snapshots = {}  # label -> {source: {"t", "data"}}
        self.dropped_changes = 0
        self.dropped_commands = 0
        # {"device","field","source","t","old","new"}
        self.changes = deque(maxlen=MAX_CHANGES)
        self.commands = deque(maxlen=MAX_COMMANDS)
        self.dropped_markers = 0
        self.markers = deque(maxlen=MAX_MARKERS)

    def _event(self, event):
        if len(self.events) == self.max_events:
            self.dropped += 1
        self.events.append(event)

    def _device(self, raw_key):
        label = self.pseudonyms.label(raw_key)
        self.devices.setdefault(label, {})
        return label

    def set_mode(self, t, mode):
        """Switch between "support" and "discovery" inside the same session."""
        self.mode = mode
        self._event({"kind": "mode", "t": t, "mode": mode})

    def record_region(self, region):
        """Record the account's cloud region (EU or US)."""
        self.region = sanitize(region, key="region")

    def record_request(
        self, t, endpoint, method, duration, http_status, outer_code, inner_code, error
    ):
        """Record one cloud request; `error` is the exception class name only."""
        self._event(
            {
                "kind": "request",
                "t": t,
                "endpoint": endpoint,
                "method": method,
                "duration_s": round(duration, 1),
                "http_status": http_status,
                "outer_code": outer_code,
                "inner_code": inner_code,
                "error": sanitize(error),
            }
        )

    def record_device_list(self, t, items):
        for entry in items:
            cid = entry.get("cid")
            if not cid:
                continue
            label = self._device(f"{cid}:{entry.get('subDeviceNo')}")
            meta = self.devices[label]
            for src, dst in (
                ("deviceType", "model"),
                ("configModule", "config_module"),
                ("currentFirmVersion", "firmware"),
            ):
                if entry.get(src) is not None:
                    meta[dst] = sanitize(entry[src], key=src)
            self._snapshot(t, label, "list", entry.get("deviceProp") or {})

    def record_status(self, t, raw_key, result):
        self._snapshot(t, self._device(raw_key), "status", result)

    def record_timer(self, t, raw_key, result):
        """Record a native-timer list; only while discovery is active."""
        if self.mode != "discovery":
            return
        self._snapshot(t, self._device(raw_key), "timer", result)

    def record_marker(self, t, raw_key, change):
        """Open a marker: remember the device's snapshots and watch the next 5 minutes."""
        label = self._device(raw_key)
        if len(self.markers) == MAX_MARKERS:
            self.dropped_markers += 1
        self.markers.append(
            {
                "device": label,
                "t": t,
                "change": change if change in MARKER_CHANGES else "other",
                "until": t + MARKER_WINDOW_S,
                "closed": None,
                "baseline": {
                    src: snap["data"] for src, snap in self.snapshots.get(label, {}).items()
                },
                "diffs": [],
                "dropped_diffs": 0,
            }
        )
        self._event({"kind": "marker", "t": t, "device": label})

    def _marker_diffs(self, t, label, source, previous, data):
        for marker in self.markers:
            if marker["device"] != label or marker["closed"] is not None:
                continue
            if t > marker["until"]:
                marker["closed"] = "window"
                continue
            if previous is None and source not in marker["baseline"]:
                continue
            old = _flatten(previous["data"] if previous else marker["baseline"][source])
            new = _flatten(data)
            for path in sorted(old.keys() | new.keys()):
                if old.get(path) == new.get(path):
                    continue
                if len(marker["diffs"]) >= MAX_MARKER_DIFFS:
                    marker["dropped_diffs"] = marker.get("dropped_diffs", 0) + 1
                    continue
                marker["diffs"].append(
                    {
                        "source": source,
                        "path": path,
                        "old": old.get(path),
                        "new": new.get(path),
                        "t": t,
                        "after_s": round(t - marker["t"], 1),
                    }
                )

    def _snapshot(self, t, label, source, raw):
        data = sanitize(raw)
        if not isinstance(data, dict):
            data = {}
        per_device = self.snapshots.setdefault(label, {})
        previous = per_device.get(source)
        self._marker_diffs(t, label, source, previous, data)
        if previous is not None:
            old = _scalars(previous["data"])
            for field, new in _scalars(data).items():
                if field in old and old[field] != new:
                    if len(self.changes) == MAX_CHANGES:
                        self.dropped_changes += 1
                    self.changes.append(
                        {
                            "device": label,
                            "field": field,
                            "source": source,
                            "t": t,
                            "old": old[field],
                            "new": new,
                        }
                    )
        per_device[source] = {"t": t, "data": data}
        self._event({"kind": source, "t": t, "device": label})
        if source in _SOURCES:
            self._confirm(t, label, source, data)

    def record_command(self, t, raw_key, method, data, outer_code, inner_code):
        label = self._device(raw_key)
        if len(self.commands) == MAX_COMMANDS:
            self.dropped_commands += 1
        self.commands.append(
            {
                "device": label,
                "method": method,
                "data": sanitize(data),
                "t": t,
                "outer_code": outer_code,
                "inner_code": inner_code,
                "confirmed": dict.fromkeys(_SOURCES),
            }
        )
        self._event({"kind": "command", "t": t, "device": label, "method": method})

    def _confirm(self, t, label, source, snapshot):
        for cmd in self.commands:
            if cmd["device"] != label or cmd["confirmed"][source] is not None or t < cmd["t"]:
                continue
            targets = {
                k: v for k, v in cmd["data"].items() if k not in _IGNORED_TARGETS and k in snapshot
            }
            if targets and all(snapshot[k] == v for k, v in targets.items()):
                cmd["confirmed"][source] = {"t": t, "after_s": round(t - cmd["t"], 1)}

    def close(self, t, reason):
        self.ended = t
        self.end_reason = reason
        for marker in self.markers:
            if marker["closed"] is None:
                marker["closed"] = reason

    def _field_lag(self):
        out = {}
        for label in self.devices:
            lists = [c for c in self.changes if c["device"] == label and c["source"] == "list"]
            used = set()
            for st in (c for c in self.changes if c["device"] == label and c["source"] == "status"):
                cands = [
                    (i, c)
                    for i, c in enumerate(lists)
                    if i not in used and c["field"] == st["field"] and c["new"] == st["new"]
                ]
                before = [x for x in cands if x[1]["t"] <= st["t"]]
                if before:
                    i, lc = max(before, key=lambda x: x[1]["t"])
                elif cands:
                    i, lc = min(cands, key=lambda x: x[1]["t"])
                else:
                    continue
                used.add(i)
                out.setdefault(label, {}).setdefault(st["field"], []).append(
                    {
                        "value": st["new"],
                        "list_t": _iso(lc["t"]),
                        "status_t": _iso(st["t"]),
                        "status_minus_list_s": round(st["t"] - lc["t"], 1),
                    }
                )
        return out

    def report(self):
        devices = {}
        for label, meta in self.devices.items():
            snaps = self.snapshots.get(label, {})
            devices[label] = {
                "model": meta.get("model"),
                "config_module": meta.get("config_module"),
                "firmware": meta.get("firmware"),
                "last_list": snaps.get("list", {}).get("data"),
                "last_status": snaps.get("status", {}).get("data"),
                "last_timer": snaps.get("timer", {}).get("data"),
            }
        events = [{**e, "t": _iso(e["t"])} for e in self.events]
        changes = [{**c, "t": _iso(c["t"])} for c in self.changes]
        commands = [
            {
                **c,
                "t": _iso(c["t"]),
                "confirmed": {
                    s: (None if v is None else {"t": _iso(v["t"]), "after_s": v["after_s"]})
                    for s, v in c["confirmed"].items()
                },
            }
            for c in self.commands
        ]
        markers = [
            {
                "dropped_diffs": 0,
                **m,
                "t": _iso(m["t"]),
                "until": _iso(m["until"]),
                "diffs": [{**d, "t": _iso(d["t"])} for d in m["diffs"]],
            }
            for m in self.markers
        ]
        return {
            "report_version": 2,
            "mode": self.mode,
            "started": _iso(self.started),
            "until": _iso(self.until),
            "ended": None if self.ended is None else _iso(self.ended),
            "end_reason": self.end_reason,
            "region": self.region,
            "dropped_events": self.dropped,
            "dropped_changes": self.dropped_changes,
            "dropped_commands": self.dropped_commands,
            "dropped_markers": self.dropped_markers,
            "markers": markers,
            "events": events,
            "devices": devices,
            "field_changes": changes,
            "field_lag": self._field_lag(),
            "commands": commands,
        }

    def to_state(self):
        return {
            "started": self.started,
            "until": self.until,
            "max_events": self.max_events,
            "ended": self.ended,
            "end_reason": self.end_reason,
            "mode": self.mode,
            "region": self.region,
            "dropped": self.dropped,
            "dropped_changes": self.dropped_changes,
            "dropped_commands": self.dropped_commands,
            "events": list(self.events),
            "devices": self.devices,
            "snapshots": self.snapshots,
            "changes": list(self.changes),
            "commands": list(self.commands),
            "markers": list(self.markers),
            "dropped_markers": self.dropped_markers,
            "pseudonyms": self.pseudonyms.export_state(),
        }

    @classmethod
    def from_state(cls, state):
        session = cls(
            state["started"],
            state["until"],
            Pseudonyms.from_state(state["pseudonyms"]),
            max_events=state["max_events"],
        )
        session.ended = state["ended"]
        session.end_reason = state["end_reason"]
        session.mode = state.get("mode", "support")
        session.region = state.get("region")
        session.dropped = state["dropped"]
        session.events.extend(state["events"])
        session.devices = state["devices"]
        session.snapshots = state["snapshots"]
        session.dropped_changes = state["dropped_changes"]
        session.dropped_commands = state["dropped_commands"]
        session.changes.extend(state["changes"])
        session.commands.extend(state["commands"])
        session.markers.extend(state.get("markers", []))
        session.dropped_markers = state.get("dropped_markers", 0)
        return session
