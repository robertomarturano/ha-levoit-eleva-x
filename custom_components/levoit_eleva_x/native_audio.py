# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Observed Audio muto state, independent of ACK and main control overlays."""

import time

from pyvesync.const import DeviceStatus
from pyvesync.utils.errors import VeSyncAPIResponseError

from .guarded import ExpiredTokenWrite, is_refusal
from .state_sync import next_outcome
from .vesync import commands


class MuteWaitingError(VeSyncAPIResponseError):
    """The last change of mute is not confirmed yet; nothing was sent."""


class NativeAudioState:
    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.available = False
        self.muted = None
        self.pending = False
        self.expected = None
        self.deadline = 0
        self.result = "none"
        self.unconfirmed = None  # number of an accepted command that never showed up

    def invalidate(self):
        self.available = False
        self.muted = None

    @property
    def shown(self):
        """The value asked for while an accepted command waits; else the one last read."""
        return self.expected if self.accepted and self.clock() < self.deadline else self.muted

    @property
    def accepted(self):
        """The cloud took the command and does not show it yet."""
        return self.pending and self.result == "acknowledged"

    def await_confirmation(self, muted, window, result="acknowledged"):
        self.expected = muted
        self.pending = True
        self.deadline = self.clock() + window
        self.result = result
        self.unconfirmed = None
        # Retain only the last observed value. An ACK never sets muted.

    def observe(self, value):
        self.invalidate()
        if type(value) is int and value in (0, 1):
            self.available = True
            self.muted = bool(value)
        if self.pending:  # an unknown value confirms nothing, but the wait still ends
            if self.muted == self.expected:
                self.pending = False
                self.result = "confirmed"
            elif self.clock() >= self.deadline:
                if self.accepted:  # a lost answer was already an error for the user
                    self.unconfirmed = next_outcome()
                self.pending = False
                self.result = "not_confirmed"
        elif self.unconfirmed and self.muted == self.expected:  # late, but it arrived
            self.unconfirmed = None
            self.result = "confirmed"


class AudioMuteControl:
    """Mixin for the adapters with the app's Mute switch (``buzzerSwitch`` 1 = muted).

    The adapter provides ``model``, ``native_audio`` and ``guarded_request``.
    """

    __slots__ = ()

    @property
    def mute_allowed(self):
        """Whether the present mode lets the sound be changed."""
        return True

    def _audio_readback(self, raw):
        """(power, mute) of a status; the Eleva accepts integers only."""
        return raw.get("powerSwitch"), raw.get("buzzerSwitch")

    async def set_audio_mute(self, muted, confirmation_window=150):
        if type(muted) is not bool:
            raise ValueError("Audio mute requires a boolean")
        if self.state.device_status != DeviceStatus.ON:
            raise VeSyncAPIResponseError("Audio mute requires an already-on purifier")
        if not self.mute_allowed:
            raise VeSyncAPIResponseError("Audio mute cannot be changed in this mode")
        response = await self.guarded_request("getPurifierStatus", {})
        raw = response["result"].get("result")
        power, mute = self._audio_readback(raw) if isinstance(raw, dict) else (None, None)
        if type(power) is not int or power != 1:
            self.native_audio.invalidate()
            raise VeSyncAPIResponseError("Audio mute requires fresh on-state evidence")
        self.native_audio.observe(mute)
        if not self.native_audio.available:
            raise VeSyncAPIResponseError("Audio mute state is unavailable")
        if self.native_audio.accepted and self.native_audio.expected == muted:
            return True  # already on its way
        if self.native_audio.pending:
            raise MuteWaitingError("The last change of mute awaits confirmation")
        # Sent also when the status shows it already: that status can be minutes old.
        command = commands.switch(self.model, "mute", muted)
        try:
            await self.guarded_request(*command)
        except ExpiredTokenWrite:
            raise  # refused for certain: nothing to await
        except Exception as err:
            if isinstance(err, VeSyncAPIResponseError) and is_refusal(self.last_response):
                raise  # the purifier said no: the state just read is still true
            # The response may have been lost after a device write; never retry.
            self.native_audio.await_confirmation(muted, confirmation_window, "unknown")
            self.native_audio.invalidate()
            raise
        self.native_audio.await_confirmation(muted, confirmation_window)
        return True
