# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Adapter of the pet odor purifiers (LAP-P201S, LAP-P501S).

Not tried on a real one: every request comes from pyvesync 3.6.0 and the VeSync app and was never
sent to a purifier. All of them are new, so none is sent again after a re-login. Must not
import ``eleva`` (circular).
"""

from pyvesync.const import ConnectionStatus, DeviceStatus
from pyvesync.utils.errors import VeSyncAPIResponseError

from .library_purifier import CONFIRMATION_WINDOW, LibraryPurifierV2
from .mapped import MappedWrites
from .native_audio import AudioMuteControl, NativeAudioState
from .vesync import commands
from .vesync.status import parse_status

_FUNCTIONS = {
    "setSwitch": "power",
    "setDisplay": "display",
    "setLightDetection": "light_detection",  # not in these models: refused by the builder
}


class SettingsUnknownError(VeSyncAPIResponseError):
    """The status lacks settings the command must repeat; nothing was sent."""


class PetOdorPurifier(AudioMuteControl, MappedWrites, LibraryPurifierV2):
    """Its own bodies for display and child lock, the app's Mute switch, and mapping.

    Mapping stays because these types were unknown, hence mappable, until 0.8.1.
    """

    __slots__ = ("native_audio",)

    def __init__(self, details, manager, feature_map):
        super().__init__(details, manager, feature_map)
        self.native_audio = NativeAudioState()

    async def get_details(self):
        previous = self.raw_status
        try:
            await super().get_details()
        finally:  # not before: an action during the read would be dropped
            self.native_audio.invalidate()
        # A new object only after a valid status.
        if self.raw_status is not previous and self.state.device_status == DeviceStatus.ON:
            self.native_audio.observe(self._audio_readback(self.raw_status)[1])

    def _audio_readback(self, raw):
        """As this model's other switches are read, so "1" and True count too."""
        try:
            status = parse_status(self.model, raw)
        except ValueError:  # no readable power state
            return None, None
        return int(status.power), None if status.mute is None else int(status.mute)

    async def _write(self, command):
        await self.guarded_request(*command)
        self.state.connection_status = ConnectionStatus.ONLINE

    def _switch_command(self, function, enabled):
        try:
            return commands.switch(self.model, function, enabled, self.raw_status)
        except ValueError:
            if function not in self.model.functions:
                raise
            # Only display on and child lock repeat settings of the status.
            raise SettingsUnknownError("Settings missing from the status") from None

    async def _switch(self, method, enabled, field):
        await self._write(self._switch_command(_FUNCTIONS[method], enabled))
        setattr(self.state, field, DeviceStatus.from_bool(enabled))
        return True

    async def toggle_child_lock(self, toggle=None):
        if toggle is None:
            toggle = not self.state.child_lock
        await self._write(self._switch_command("child_lock", toggle))
        self.state.child_lock = toggle
        return True

    async def set_fan_speed(self, speed=None):
        speed = speed if speed is not None else self.state.fan_set_level or self.model.levels[0]
        await self._write(commands.level(self.model, speed))
        self.state.fan_level = self.state.fan_set_level = speed
        self.state.mode = "manual"
        self.state.device_status = DeviceStatus.ON
        return True

    async def set_mode(self, mode, confirmation_window=CONFIRMATION_WINDOW):
        if mode == "manual":
            return await self.set_fan_speed()
        await self._write(commands.mode(self.model, mode))
        self.state.mode = mode
        self.state.device_status = DeviceStatus.ON
        return True
