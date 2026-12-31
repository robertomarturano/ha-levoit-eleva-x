# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Bounded reconciliation between acknowledged commands and cloud state."""

import time
from dataclasses import dataclass, field
from itertools import count

CONFIRMATION_WINDOW = 150
CONFIRMATION_DELAYS = (2, 3, 5, 10, 20, 20) + (30,) * 18

COMMAND_FIELDS = {
    "turn_on": ("device_status",),
    "turn_off": ("device_status",),
    "set_fan_speed": ("device_status", "mode", "fan_level", "fan_set_level"),
    "set_mode": ("device_status", "mode"),
    "toggle_display": ("display_set_status",),
    "toggle_child_lock": ("child_lock",),
    "toggle_light_detection": ("light_detection_switch",),
    "set_fan_angle": ("fan_rotate_angle",),
    "set_quiet_period": ("quiet_period",),
    "set_nightlight_mode": ("nightlight_status",),
}


# A number for each accepted command that was never confirmed: what was already said is known.
next_outcome = count(1).__next__

# Field of the state -> entity that commands it, by the end of its unique ID.
FIELD_ENTITIES = {
    "device_status": "fan",
    "mode": "fan",
    "fan_set_level": "fan",
    "display_set_status": "display",
    "light_detection_switch": "light_detection",
    "fan_rotate_angle": "fan_angle",
    "nightlight_status": "nightlight",
}  # child_lock and quiet_period have the same name

READ_FIELDS = frozenset(name for names in COMMAND_FIELDS.values() for name in names)
LEVEL_FIELDS = ("fan_level", "fan_set_level")

# Fields a newer command makes meaningless: they are held instead of showing the old status.
SUPERSEDED_FIELDS = {
    "turn_off": ("mode", "fan_level", "fan_set_level"),
    "set_mode": ("fan_level", "fan_set_level"),
}


class AwaitedValues:
    """Values sent for one field that the cloud has still to show, oldest first.

    The status is late but keeps the order: after two opposite commands it can still show the
    value from before both, which equals the second one. So a value counts only once the cloud
    has moved, and the last command is confirmed only after the ones before it. If a value is
    never seen, because the next read came too late, the confirmation window ends the wait.
    """

    def __init__(self, value, shown):
        self._values = [value]
        self._shown = shown  # last value read from the cloud, None if never read

    def add(self, value):
        if value != self._values[-1]:
            self._values.append(value)

    def observe(self, read):
        """Whether the cloud has now shown the last command."""
        if read is None:
            return False
        moved = self._shown is not None and read != self._shown
        self._shown = read
        if read in self._values and (moved or len(self._values) == 1):
            del self._values[: self._values.index(read) + 1]
        return not self._values


@dataclass
class HeldField:
    """A superseded field while the command that superseded it waits."""

    cause: tuple  # fields set by that command
    stored: object  # mode or level to keep; commands and unread releases use the level
    shown: bool  # False: displayed as unknown

    @property
    def value(self):
        return self.stored if self.shown else None


@dataclass
class LateModes:
    """Modes a status may still show after the newer command that replaced them."""

    shown: str  # the mode commanded last
    modes: set
    deadline: float


@dataclass
class PendingState:
    expected: dict
    deadlines: dict
    held: dict = field(default_factory=dict)
    # AwaitedValues of the expected fields, and of the ones a newer command superseded: the
    # status still goes through those values too.
    awaited: dict = field(default_factory=dict)
    # Cloud levels older than a commanded one not shown yet: not a newer change elsewhere.
    stale_levels: set = field(default_factory=set)

    def expect(self, name, value, deadline, shown, fast):
        """Await a value; ``fast`` forgets the ones sent before, already out of the way."""
        if fast or name not in self.awaited:
            self.awaited[name] = AwaitedValues(value, shown)
        else:
            self.awaited[name].add(value)
        self.expected[name] = value
        self.deadlines[name] = deadline

    def drop(self, name):
        """Stop expecting a superseded field; the value it was sent, if any."""
        self.deadlines.pop(name, None)
        return self.expected.pop(name, None)

    def observe_superseded(self, read):
        for name in [name for name in self.awaited if name not in self.expected]:
            if self.awaited[name].observe(read.get(name)):
                self.awaited.pop(name)


class CommandStateTracker:
    """Bound each pending field independently and expose only affected controls."""

    def __init__(self, clock=time.monotonic, confirmation_window=CONFIRMATION_WINDOW):
        self._clock = clock
        self.confirmation_window = confirmation_window
        self._pending = {}
        self._results = {}
        self._field_results = {}
        self._cloud = {}  # last value actually read of each field
        self._late_modes = {}
        # Accepted, but not shown by the end of the window: field -> (value, outcome number).
        self._unconfirmed = {}

    def _cloud_level(self, key):
        return self._cloud.get(key, {}).get("fan_set_level")

    def acknowledge(self, key, method, state, *, show_levels=False, fast=()):
        """An accepted command: its values are shown until the status confirms them.

        ``show_levels`` keeps the last speed on view when a mode makes it meaningless, for the
        models that did so before they had a confirmation window. ``fast`` names the fields
        that the next read shows as they are: the first equal value confirms them.
        """
        # Newer on the same control: what an earlier command of it left is no longer of interest.
        entities = {FIELD_ENTITIES.get(name, name) for name in COMMAND_FIELDS.get(method, ())}
        for name in list(self._unconfirmed.get(key, {})):
            if FIELD_ENTITIES.get(name, name) in entities:
                self._forget_unconfirmed(key, name)
        expected = {
            name: getattr(state, name)
            for name in COMMAND_FIELDS.get(method, ())
            if getattr(state, name, None) is not None
        }
        if method != "turn_off" and expected.get("device_status") == "off":
            # pyvesync leaves the power of an LV131S as it was after a mode or a speed: only
            # the status can tell whether that switched it on.
            del expected["device_status"]
            if (waiting := self._pending.get(key)) is not None:
                waiting.drop("device_status")
                self._field_results[key].pop("device_status", None)
        if not expected:
            # An unacknowledged field of this command must not uncover the held ones.
            self._apply_held(key, state)
            return
        pending = self._pending.get(key)
        if pending is None:
            pending = PendingState({}, {})
            self._pending[key] = pending
            self._field_results[key] = {}
        if "fan_set_level" in expected or expected.get("mode") == "manual":
            self._note_level_command(key, pending, state)
        if "mode" in expected:
            self._note_mode_command(key, pending, expected["mode"])
        self._supersede(key, pending, method, state, tuple(expected), show_levels)
        deadline = self._clock() + self.confirmation_window
        shown = self._cloud.get(key, {})
        for name, value in expected.items():
            pending.held.pop(name, None)
            pending.expect(name, value, deadline, shown.get(name), name in fast)
            self._field_results[key][name] = "pending"
        self._results[key] = "pending"
        self._apply_held(key, state)

    def _note_mode_command(self, key, pending, mode):
        """ECO and Auto differ only in the profile, so they are easily pressed in a row.

        A status older than both can equal the second one and confirm it; the first one,
        shown after that, is then late and not a change made elsewhere.
        """
        previous = pending.expected.get("mode")
        late = self._late_modes.pop(key, None)
        modes = set()
        if late is not None and self._clock() < late.deadline:
            # The one shown until now too: an old status may have confirmed it.
            modes = late.modes | {late.shown}
        if previous is not None and "eco" in (previous, mode):
            modes.add(previous)
        modes.discard(mode)
        if modes:
            deadline = self._clock() + self.confirmation_window
            self._late_modes[key] = LateModes(mode, modes, deadline)

    def _hide_late_mode(self, key, state):
        late = self._late_modes.get(key)
        if late is None:
            return
        if self._clock() >= late.deadline:
            self._late_modes.pop(key)
        elif getattr(state, "mode", None) in late.modes:
            state.mode = late.shown

    def _note_level_command(self, key, pending, state):
        """A command sends a level: what the cloud showed or was sent before is now old."""
        held = pending.held.get("fan_set_level")
        previous = pending.expected.get("fan_set_level", held.stored if held else None)
        pending.stale_levels.update(
            level for level in (previous, self._cloud_level(key)) if level is not None
        )
        # The level being sent is the one awaited, however often it was sent or shown before.
        pending.stale_levels.discard(getattr(state, "fan_set_level", None))

    def _supersede(self, key, pending, method, state, cause, show_levels=False):
        """Hold what this command makes meaningless: the status still shows old values.

        Three cases. The manual preset supersedes nothing new: fields already held take the
        value being sent and are shown. Any other mode: both levels are held and shown as
        unknown. Turning off: mode and levels are held; the mode and the stored level stay
        shown, the running level is unknown. With ``show_levels`` no level becomes unknown.
        """
        # The manual preset sends the level again: a pending one is still awaited.
        manual = method == "set_mode" and getattr(state, "mode", None) == "manual"
        for name in SUPERSEDED_FIELDS.get(method, ()):
            previous = pending.held.get(name)
            if manual:
                if previous is not None:
                    pending.held[name] = HeldField(cause, getattr(state, name, None), True)
                continue
            commanded = pending.drop(name)
            self._field_results[key].pop(name, None)
            # The mode is kept only if commanded; the state holds the commanded or read level.
            stored = commanded if name == "mode" else getattr(state, name, None)
            if stored is None and previous is not None:
                stored = previous.stored
            if name == "mode" and stored is None:
                continue
            # Off keeps the mode and the stored level: together they name Turbo.
            shown = (
                show_levels or name == "mode" or (method == "turn_off" and name == "fan_set_level")
            )
            pending.held[name] = HeldField(cause, stored, shown)
            if name == "fan_set_level" and stored == self._cloud_level(key):
                pending.stale_levels.clear()

    def _apply_held(self, key, state):
        pending = self._pending.get(key)
        if pending is not None:
            for name, held in pending.held.items():
                setattr(state, name, held.value)

    def reapply(self, key, state):
        """After a failed read: show the waiting values again."""
        pending = self._pending.get(key)
        if pending is not None:
            for name, value in pending.expected.items():
                setattr(state, name, value)
            self._apply_held(key, state)

    def restore(self, key, state):
        """Before a command: give back the stored level, which the manual preset sends."""
        pending = self._pending.get(key)
        held = pending.held.get("fan_set_level") if pending else None
        if held is not None and held.stored is not None:
            state.fan_set_level = held.stored

    def reconcile(self, key, state, fields=None):
        """Check pending fields against a fresh read; `fields` limits it to what was read."""
        read = {
            name: value
            for name in READ_FIELDS
            if (fields is None or name in fields)
            and (value := getattr(state, name, None)) is not None
        }
        self._cloud.setdefault(key, {}).update(read)
        for name, (value, _) in list(self._unconfirmed.get(key, {}).items()):
            if read.get(name) == value:  # late, but it arrived
                self._forget_unconfirmed(key, name)
        level = read.get("fan_set_level")
        pending = self._pending.get(key)
        if pending is None:
            self._hide_late_mode(key, state)
            return
        held_level = pending.held.get("fan_set_level")
        if held_level is not None and level is not None and level not in pending.stale_levels:
            # The command showed up, or a newer change made elsewhere.
            held_level.stored = level
            pending.stale_levels.clear()
        pending.observe_superseded(read)
        for name, expected in list(pending.expected.items()):
            if fields is not None and name not in fields:
                # Not in this read: the state still holds the acknowledged overlay.
                continue
            shown = pending.awaited[name].observe(read.get(name))
            if not shown and self._clock() < pending.deadlines[name]:
                setattr(state, name, expected)
                continue
            shown = shown or read.get(name) == expected
            self._field_results[key][name] = "confirmed" if shown else "not_confirmed"
            if not shown and name != "fan_level":  # which no command sets: it is only reported
                self._unconfirmed.setdefault(key, {})[name] = (expected, next_outcome())
            pending.drop(name)
            pending.awaited.pop(name)
        for name, held in list(pending.held.items()):
            if any(cause in pending.expected for cause in held.cause):
                continue
            pending.held.pop(name)
            # fan_level is not given back: it is a reported value that no command sends, so it
            # stays None until a read carries it.
            if name == "fan_set_level" and fields is not None and name not in fields:
                # Nothing read it: leaving it unknown would make the manual preset send 1.
                state.fan_set_level = held.stored
        if "mode" not in pending.expected:
            self._hide_late_mode(key, state)
        self._apply_held(key, state)
        if pending.expected:
            self._results[key] = "pending"
        else:
            self._pending.pop(key)
            results = self._field_results[key].values()
            if "not_confirmed" in results:
                self._results[key] = "not_confirmed"
            else:
                self._results[key] = "confirmed" if results else "none"

    def has_pending(self, key, fields=None):
        pending = self._pending.get(key)
        return bool(
            pending and (fields is None or any(field in pending.expected for field in fields))
        )

    def pending_fields(self, key):
        pending = self._pending.get(key)
        return sorted(pending.expected) if pending else []

    def field_results(self, key):
        return dict(self._field_results.get(key, {}))

    def abandon(self, key, method):
        """A newer command got no answer: its fields show again what is read, whatever it is."""
        pending = self._pending.get(key)
        names = COMMAND_FIELDS.get(method, ()) + SUPERSEDED_FIELDS.get(method, ())
        if "mode" in names:
            self._late_modes.pop(key, None)
        for name in names if pending else ():
            pending.drop(name)
            pending.awaited.pop(name, None)
            self._field_results[key].pop(name, None)

    def _forget_unconfirmed(self, key, name):
        self._unconfirmed.get(key, {}).pop(name, None)

    def keep_unconfirmed(self, previous):
        """Take over what an earlier tracker of the same purifiers knows was not confirmed."""
        self._unconfirmed = previous._unconfirmed

    def unconfirmed(self, key):
        """Fields whose accepted command never showed up -> number of that outcome."""
        return {name: number for name, (_, number) in self._unconfirmed.get(key, {}).items()}

    def result(self, key):
        return self._results.get(key, "none")

    def retain_devices(self, keys):
        keys = set(keys)
        stores = (
            self._pending,
            self._results,
            self._field_results,
            self._cloud,
            self._late_modes,
            self._unconfirmed,
        )
        for store in stores:
            for key in set(store) - keys:
                store.pop(key)


@dataclass
class WrittenSetting:
    value: object
    before: object  # status value when the command was sent
    deadline: float
    certain: bool  # False: no answer, so the command may or may not have landed
    repeated: bool  # written again before the status showed the previous write
    listed: bool = False  # the device list already showed the value

    def explains(self, listed_value):
        """Whether the device list can show this value without a newer change elsewhere."""
        return listed_value == self.value or (not self.listed and listed_value == self.before)


class WrittenSettings:
    """Settings written by mapped commands that ``getPurifierStatus`` may not show yet.

    A command that repeats its sibling settings must repeat these, not the old ones still in
    the status. An entry ends when the status shows the value or any other change,
    or with the confirmation window. One object per config entry, shared by the client before
    a reload and the one after it.
    """

    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self._entries = {}
        self._eco = {}

    def eco(self, key, own):
        """The ECO note of a purifier, one for every client; ``own`` if there is none yet."""
        return self._eco.setdefault(key, own)

    def record(self, key, path, value, before, window, *, certain=True, judged=False):
        """``judged``: the outcome of an earlier write of this path is already known."""
        repeated = not judged and (key, path) in self._entries
        self._entries[(key, path)] = WrittenSetting(
            value, before, self.clock() + window, certain, repeated
        )

    def observe_list(self, key, path, listed_value):
        entry = self._entries.get((key, path))
        if entry is not None and listed_value == entry.value:
            entry.listed = True

    def observe(self, key, read):
        """Reconcile with a fresh status; ``read`` gives the status value of a path."""
        for (k, path), entry in list(self._entries.items()):
            if k != key:
                continue
            shown = read(path)
            # After two quick writes the status may still show the first one: only time tells.
            settled = not entry.repeated and (shown == entry.value or shown != entry.before)
            if settled or self.clock() >= entry.deadline:
                self._entries.pop((k, path))

    def pending(self, key):
        now = self.clock()
        return {
            path: entry
            for (k, path), entry in self._entries.items()
            if k == key and now < entry.deadline
        }

    def retain_devices(self, keys):
        self._entries = {k: v for k, v in self._entries.items() if k[0] in keys}
        self._eco = {k: v for k, v in self._eco.items() if k in keys}
