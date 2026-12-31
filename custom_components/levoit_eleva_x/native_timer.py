# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Native timer contract and state.

``NativeTimerState`` (Eleva, verified on the 300X EU) follows ``getTimerV2``; its reported values
never become a local countdown. ``StatusTimerState`` (EverestAir, Vital, pet odor) follows the
remaining time of a status that can be minutes old, so there the end time is what is kept.
"""

import time
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from math import ceil

from .state_sync import next_outcome

MAX_TIMER_MINUTES = 1439
# Read latency moves the computed end by a few seconds; keep the previous end within this.
END_TOLERANCE = timedelta(seconds=5)
# How old a status can be, measured on a real EverestAir: a command shows up to 185 s
# later, and the values change every 3 to 3.5 minutes. Not wider for rare reads: that would
# take a timer postponed in the app for an old status.
STATUS_LAG = 185
STATUS_CADENCE = 210
STATUS_AGE = timedelta(seconds=STATUS_LAG + STATUS_CADENCE)
# An old status shows more than the time left, never less: beyond the latency of one request
# (20 s) and rounding, the end kept so far was too late.
EARLY_TOLERANCE = timedelta(seconds=30)


def successful_result(response):
    if (
        not isinstance(response, dict)
        or type(response.get("code")) is not int
        or response["code"] != 0
    ):
        raise ValueError("Invalid timer acknowledgement")
    middle = response.get("result")
    if not isinstance(middle, dict) or type(middle.get("code")) is not int or middle["code"] != 0:
        raise ValueError("Invalid timer acknowledgement")
    result = middle.get("result")
    if not isinstance(result, dict):
        raise ValueError("Invalid timer result")
    return result


def parse_timer(response):
    timers = successful_result(response).get("timers")
    if not isinstance(timers, list) or len(timers) > 1:
        raise ValueError("Unknown or ambiguous native timer list")
    if not timers:
        return None
    timer = timers[0]
    if not isinstance(timer, dict):
        raise ValueError("Invalid native timer")
    for field in ("id", "total", "remain"):
        if type(timer.get(field)) is not int or timer[field] < 0:
            raise ValueError("Invalid native timer number")
    if timer["total"] <= 0 or timer["remain"] > timer["total"]:
        raise ValueError("Invalid native timer duration")
    actions = timer.get("startAct")
    if not isinstance(actions, list) or len(actions) != 1 or not isinstance(actions[0], dict):
        raise ValueError("Unsupported native timer action")
    action = actions[0]
    if (
        action.get("type") != "powerSwitch"
        or type(action.get("act")) is not int
        or action["act"] != 0
        or type(action.get("num")) is not int
        or action["num"] != 0
    ):
        raise ValueError("Unsupported native timer action")
    return {field: timer[field] for field in ("id", "total", "remain")}


def timer_payload(minutes):
    if (
        isinstance(minutes, bool)
        or not isinstance(minutes, (int, float))
        or not 1 <= minutes <= MAX_TIMER_MINUTES
        or int(minutes) != minutes
    ):
        raise ValueError("Timer duration must be whole minutes from 1 to 1439")
    return {"startAct": [{"type": "powerSwitch", "num": 0, "act": 0}], "total": int(minutes) * 60}


def creation_id(response):
    value = successful_result(response).get("id")
    if type(value) is not int or value < 0:
        raise ValueError("Missing native timer ID")
    return value


class NativeTimerState:
    """Observed snapshot plus bounded ACK tracking, without optimistic overlays."""

    def __init__(self, clock=time.monotonic, wall=lambda: datetime.now(UTC)):
        self.clock = clock
        self.wall = wall
        self._end = None  # (timer id, end time) derived from the last observed remain
        self.available = False
        self.timer = None
        self.pending = False
        self.expected = None
        self.deadline = 0
        self.result = "none"
        self.unconfirmed = None  # number of an accepted command that never showed up

    def invalidate(self):
        self.available = False
        self.timer = None

    @property
    def waiting(self):
        """What the timer window shows as waiting; here its own list tells within seconds."""
        return self.pending

    @property
    def ends_at(self):
        if not self.available or self.timer is None or self._end is None:
            return None
        return self._end[1]

    def _track_end(self, timer):
        if timer is None:
            self._end = None
            return
        same = self._end is not None and self._end[0] == timer["id"]
        if same and timer["remain"] == 0:
            return  # A fired timer still listed at zero keeps its end; "now" is not the end.
        end = (self.wall() + timedelta(seconds=timer["remain"])).replace(microsecond=0)
        if same and abs(end - self._end[1]) <= END_TOLERANCE:
            return
        self._end = (timer["id"], end)

    def acknowledge(self, timer_id, total, window):
        self.expected = (timer_id, total) if timer_id is not None else None
        self.deadline = self.clock() + window
        self.pending = True
        self.result = "acknowledged"
        self.unconfirmed = None
        self.invalidate()

    def observe(self, response):
        self.invalidate()
        timer = parse_timer(response)
        self.timer = timer
        self._track_end(timer)
        self.available = True
        actual = (timer["id"], timer["total"]) if timer is not None else None
        if not self.pending:
            if self.unconfirmed and actual == self.expected:  # late, but it arrived
                self.unconfirmed = None
                self.result = "confirmed"
            return
        if actual == self.expected:
            self.pending = False
            self.result = "confirmed"
        elif self.clock() >= self.deadline:
            self.pending = False
            self.result = "not_confirmed"
            self.unconfirmed = next_outcome()


@dataclass(frozen=True)
class Countdown:
    total: int
    ends: datetime
    timer_id: int | None = None  # known only for a timer started from here
    seen: bool = False  # a status showed it
    doubtful: bool = False  # the last value fits, but also another timer set in the app


class StatusTimerState:
    """Off timer known from ``timerRemain``, with the same readable names as NativeTimerState.

    The end time is computed once and kept while a running countdown explains the values read.
    Within the confirmation window a command prevails over the older status; then the cloud wins.
    A creation it has not shown by then is remembered, and recognised if it shows up later.
    """

    def __init__(self, clock=time.monotonic, wall=lambda: datetime.now(UTC)):
        self.clock = clock
        self.wall = wall
        self.result = "none"
        self.pending = False
        self.cancelling = False  # the pending command is a cancellation
        self.deadline = 0
        self._window = 0
        self._uncertain = False  # no answer yet, or lost: nothing is shown
        self._readable = False
        self._countdown = None
        self._unconfirmed = None  # a creation the status had not shown by the window's end
        self._previous = None  # a timer that had run out when the pending one was started
        self._last = None  # last remaining time read
        self._before = None  # to restore if the cloud refuses the command
        self._accepted = False  # the cloud took the pending command
        self.unconfirmed = None  # number of an accepted command that never showed up
        self._cancelled = False  # that command was a cancellation

    @property
    def available(self):
        return self._readable and not self._uncertain

    def _running(self):
        """The countdown, also while it is not shown; one that ran out is over."""
        countdown = self._countdown
        if countdown is None or self.cancelling or self.wall() >= countdown.ends:
            return None
        return countdown

    @property
    def running(self):
        return self._running() is not None

    @property
    def waiting(self):
        """Pending, unless it is a timer the purifier had and that has run out since.

        No status may ever show that one. The reads that look for it go on (``pending``).
        """
        if not self.pending or self.cancelling or self.result != "acknowledged":
            return self.pending
        return self.wall() < self._countdown.ends

    @property
    def timer_id(self):
        countdown = self._running()
        return countdown.timer_id if countdown else None

    @property
    def doubtful(self):
        """The timer in the purifier may be another one: read the list before deleting."""
        countdown = self._running()
        return countdown is not None and countdown.doubtful

    @property
    def can_stop(self):
        """Also while the creation waits for the status: accepted, and its identifier known."""
        return self.available and self.timer_id is not None

    @property
    def timer(self):
        countdown = self._running() if self.available else None
        if countdown is None:
            return None
        remain = max(0, ceil((countdown.ends - self.wall()).total_seconds()))
        return {"id": countdown.timer_id, "total": countdown.total, "remain": remain}

    @property
    def ends_at(self):
        countdown = self._running() if self.available else None
        return countdown.ends if countdown else None

    # --- commands: expect_*, send, then acknowledge or refused --------------------------

    def expect_created(self, total, window):
        self._expect(False, window, Countdown(total, self._end(total)))

    def show_listed(self, found, window):
        """A timer just read from the list, which the status may show only minutes later."""
        if found["remain"] == 0:
            return  # over, although still listed
        countdown = Countdown(found["total"], self._end(found["remain"]), found["id"])
        self._expect(False, window, countdown)
        self._uncertain = False
        self.result = "acknowledged"

    def expect_cancelled(self, window, found=None):
        """``found``: the timer just read from the list, for one the status did not show."""
        countdown = self._running()
        if countdown is None and found is not None:
            countdown = Countdown(found["total"], self._end(found["remain"]))
        self._expect(True, window, countdown)

    def _expect(self, cancelling, window, countdown):
        self._before = (
            self._countdown,
            self._unconfirmed,
            self.pending,
            self.cancelling,
            self.deadline,
            self._uncertain,
            self.result,
            self._accepted,
            self.unconfirmed,
            self._cancelled,
            self._previous,
        )
        if not cancelling:
            before = self._countdown or self._unconfirmed  # the second: given up, still unseen
            ended = before is not None and self.wall() >= before.ends
            self._previous = before if ended else None
        self._countdown, self._unconfirmed = countdown, None
        self.pending, self.cancelling = True, cancelling
        self._window = window
        self.deadline = self.clock() + window
        self._uncertain = True
        self._accepted = False
        self.unconfirmed = None
        self.result = "unknown"

    def acknowledge(self, timer_id=None):
        """The cloud accepted the command: the window starts now."""
        if not self.cancelling:
            total = self._countdown.total
            self._countdown = Countdown(total, self._end(total), timer_id)
        self.deadline = self.clock() + self._window
        self._uncertain = False
        self._accepted = True
        self.result = "acknowledged"

    def refused(self):
        """Nothing changed; an identifier refused for a cancellation is not used again."""
        cancelling = self.cancelling
        (
            self._countdown,
            self._unconfirmed,
            self.pending,
            self.cancelling,
            self.deadline,
            self._uncertain,
            self.result,
            self._accepted,
            self.unconfirmed,
            self._cancelled,
            self._previous,
        ) = self._before
        if cancelling and self._countdown is not None:
            self._countdown = replace(self._countdown, timer_id=None)

    # --- status -------------------------------------------------------------------------

    def observe_remaining(self, seconds, *, on=True):
        """The remaining seconds of a fresh status read; None when it does not say.

        ``on`` is the power in the same status: once off, no timer is left to speak of.
        """
        self._readable = seconds is not None
        if self.unconfirmed and (not on or (self._cancelled and seconds == 0)):
            self.unconfirmed = None  # late, but it arrived
        cancelled = self.cancelling
        late = self.pending and self.clock() >= self.deadline
        if seconds is None:
            if late:
                self._settle("not_confirmed", on)
            return
        if self.pending:
            confirmed = self._confirms(seconds, late)
            if not confirmed and not late:
                self._note_cancelled(seconds)
                self._last = seconds
                return
            self._settle("confirmed" if confirmed else "not_confirmed", on)
        self._countdown = self._follow(seconds)
        self._last = seconds
        # A failed creation is not said beside a running timer. A failed cancellation is, but
        # only at the read that ends it: the popup waits for it.
        if self.running and self.result == "not_confirmed" and not cancelled:
            self.result = "none"

    def _settle(self, result, on):
        # A timer that has run out, or whose purifier is off, may have come and gone unseen: the
        # status changes every three minutes or more.
        over = not on or (not self.cancelling and self.wall() >= self._countdown.ends)
        if result == "not_confirmed" and self._accepted and not over:
            self.unconfirmed, self._cancelled = next_outcome(), self.cancelling
        if result == "not_confirmed" and not self.cancelling:
            self._unconfirmed, self._countdown = self._countdown, None
        if result == "not_confirmed" and self._accepted and over:
            result = "none"  # nor does the timer window say anything
        self.pending = self.cancelling = self._uncertain = False
        self.result = result

    def _confirms(self, seconds, late):
        countdown = self._countdown
        if self.cancelling:
            # A zero can be older than a timer that no status has shown yet.
            return seconds == 0 and (late or countdown is None or countdown.seen)
        if not late and self._shows_previous(seconds):
            return False
        # Less than what is left belongs to an earlier timer.
        return self._shows_created(countdown, seconds)

    def _shows_previous(self, seconds):
        """Whether an old status can still speak of the timer that ran out before this one."""
        if self._previous is None or seconds == 0:
            return False
        if self._explains(self._previous, seconds):
            self._previous = replace(self._previous, seen=True)
            return True
        self._previous = None  # more time left than before: the new timer has arrived
        return False

    def _shows_created(self, countdown, seconds):
        delay = self._delay(countdown, seconds)
        return 0 < seconds <= countdown.total and delay >= -EARLY_TOLERANCE

    def _note_cancelled(self, seconds):
        countdown = self._countdown
        if self.cancelling and countdown and seconds and self._explains(countdown, seconds):
            self._countdown = replace(countdown, seen=True)

    def _end(self, seconds):
        return (self.wall() + timedelta(seconds=seconds)).replace(microsecond=0)

    def _delay(self, countdown, seconds):
        """How much later than the end kept so far this value would put it."""
        return self.wall() + timedelta(seconds=seconds) - countdown.ends

    def _explains(self, countdown, seconds):
        """Whether the countdown kept so far can show this value in a status."""
        if countdown.seen and seconds > self._last:
            return False  # a countdown never grows
        delay = abs(self._delay(countdown, seconds))
        return seconds <= countdown.total and delay <= STATUS_AGE

    def _started_elsewhere(self, seconds):
        """Its total is not reported: the first value seen, in whole minutes as in the app."""
        return Countdown(ceil(seconds / 60) * 60, self._end(seconds), seen=True)

    def _follow(self, seconds):
        """The countdown after this value, with no command waiting."""
        countdown = self._countdown
        if seconds == 0:
            return None
        if countdown is not None and countdown.seen and seconds == self._last:
            return countdown  # the same status again
        if countdown is None or not self._explains(countdown, seconds):
            countdown = self._unconfirmed
            if (
                countdown is None
                or not self._shows_created(countdown, seconds)
                or not self._explains(countdown, seconds)
            ):
                return self._started_elsewhere(seconds)
            self._unconfirmed = self.unconfirmed = None
            self.result = "confirmed"
        delay = self._delay(countdown, seconds)
        if delay < -EARLY_TOLERANCE:
            # The first value was already old, or the timer was changed elsewhere: in that
            # case our identifier would be the wrong one.
            return replace(countdown, ends=self._end(seconds), timer_id=None, seen=True)
        return replace(countdown, seen=True, doubtful=delay > EARLY_TOLERANCE)
