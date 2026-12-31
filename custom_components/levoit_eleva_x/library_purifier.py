# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Adapter of the EverestAir, Vital and pet odor purifiers, on the pyvesync V2 class.

At the end, the two small corrections of the pyvesync classes of the Core and the Sprout.

Must not import ``eleva`` (circular): the manager there picks the adapter of each type.
"""

import logging
import time
from asyncio import sleep
from dataclasses import dataclass

from pyvesync.const import ConnectionStatus, DeviceStatus, NightlightModes
from pyvesync.devices.vesyncpurifier import (
    VeSyncAirBaseV2,
    VeSyncAirBypass,
    VeSyncAirSprout,
)
from pyvesync.utils.errors import (
    VeSyncAPIResponseError,
    VeSyncError,
    VeSyncLoginError,
    VeSyncRateLimitError,
    VeSyncTokenError,
)
from pyvesync.utils.helpers import Helpers

from .eleva_protocol import DisplayInterlockError, mode_payload, switch_payload
from .guarded import GuardedRequests, UnknownAnswer, is_refusal
from .native_timer import StatusTimerState, creation_id, parse_timer, timer_payload
from .vesync import commands
from .vesync.models import MODELS
from .vesync.status import integer, parse_status

_LOGGER = logging.getLogger(__name__)
CONFIRMATION_WINDOW = 150
LIST_RETRY_DELAY = 2  # seconds; list, wait and write share the 20 s of one command
ECO = "eco"


class PowerRequiredError(VeSyncAPIResponseError):
    """The command is refused while the purifier is off; nothing was sent."""


class TimerActiveError(VeSyncAPIResponseError):
    """The purifier already lists an off timer; no other one was added."""


class TimerNotFoundError(VeSyncAPIResponseError):
    """The purifier lists no single off timer to cancel; nothing was deleted."""


@dataclass
class EcoSent:
    """ECO sent from here and not cleared: the status shows it minutes later."""

    sent: bool = False
    before: str | None = None  # profile shown when it was sent
    deadline: float = 0.0


def _device_status(value):
    return None if value is None else DeviceStatus.from_bool(value)


class LibraryPurifierV2(GuardedRequests, VeSyncAirBaseV2):
    """V2 purifiers (EverestAir, Vital, pet odor) with every requested write sent.

    pyvesync 3.4.2 answers True without sending when its cached state already matches, and
    compares light detection with the ambient-light reading (upstream PR 551). It
    also discards a status that lacks one field; here only that field is unknown.
    """

    __slots__ = (
        "model",
        "raw_status",
        "raw_list_prop",
        "clock",
        "native_timer",
        "eco",
        "_light_detection_reported",
        "room_lit",
        "refused_function",
    )
    speed_selects_manual = True

    def __init__(self, details, manager, feature_map):
        super().__init__(details, manager, feature_map)
        self.model = MODELS[details.deviceType]
        self.modes = list(self.model.modes)
        self.raw_status = None  # last valid getPurifierStatus result
        self.raw_list_prop = None
        self.clock = time.monotonic
        self.native_timer = StatusTimerState(clock=lambda: self.clock())
        self.eco = EcoSent()  # the client replaces it with the one kept over a reload
        self._light_detection_reported = False
        self.room_lit = None
        # Set when the refused request of a command is another function than its method's.
        self.refused_function = None

    async def get_details(self):
        response = await self.call_bypassv2_api("getPurifierStatus")
        outer = self._valid_result(response, "get_details")
        raw = outer.get("result") if outer is not None else None
        try:
            status = parse_status(self.model, raw)
        except ValueError:
            # Not raised: the client tells a refused login from the last response.
            self.state.connection_status = ConnectionStatus.OFFLINE
            return
        self.raw_status = raw
        self._note_profile(status.profile)
        self.native_timer.observe_remaining(status.timer_remaining, on=bool(status.power))
        state = self.state
        state.device_status = DeviceStatus.from_bool(status.power)
        state.mode = status.mode
        state.fan_level = status.level_now
        state.fan_set_level = status.level_set
        state.filter_life = status.filter_life
        state.pm1, state.pm25, state.pm10 = status.pm1, status.pm25, status.pm10
        state.air_quality_level = status.air_level
        # AQPercent is another scale, so never an AQI: kept as pyvesync names it.
        state.aq_percent = integer(raw.get("AQPercent"))
        state.child_lock = status.child_lock
        state.display_set_status = _device_status(status.display)
        state.display_status = _device_status(status.display_now)
        state.light_detection_switch = _device_status(status.light_detection)
        self._light_detection_reported |= status.light_detection is not None
        state.light_detection_status = _device_status(status.ambient_light)
        self.room_lit = status.room_lit
        state.auto_preference_type = status.profile
        state.auto_room_size = status.room_size
        state.fan_rotate_angle = status.angle
        state.filter_open_state = integer(raw.get("filterOpenState")) == 1
        state.connection_status = ConnectionStatus.ONLINE

    def _note_profile(self, reported):
        """Forget the ECO sent from here once the status speaks for itself.

        It does when it shows ECO, or a profile chosen elsewhere since. The profile that was
        there before, or `default`, can still be a status older than the command, but only
        within the confirmation window.
        """
        eco = self.eco
        if self.clock() >= eco.deadline:
            eco.sent = False
        elif reported == ECO:
            if eco.before != ECO:
                eco.sent = False
        elif reported not in (None, "default", eco.before):
            eco.sent = False

    async def _switch(self, method, enabled, field):
        response = await self.call_bypassv2_api(method, switch_payload(method, enabled, self.model))
        if Helpers.process_dev_response(_LOGGER, method, self, response) is None:
            return False
        setattr(self.state, field, DeviceStatus.from_bool(enabled))
        self.state.connection_status = ConnectionStatus.ONLINE
        return True

    async def toggle_switch(self, toggle=None):
        if toggle is None:
            toggle = self.state.device_status != DeviceStatus.ON
        return await self._switch("setSwitch", toggle, "device_status")

    async def toggle_light_detection(self, toggle=None):
        if toggle is None:
            toggle = self.state.light_detection_switch != DeviceStatus.ON
        return await self._switch("setLightDetection", toggle, "light_detection_switch")

    async def toggle_display(self, mode):
        # The setting blocks the display, not the light currently measured. Unknown blocks too,
        # but not on a purifier that never reported it: it would lose the display.
        setting = self.state.light_detection_switch
        if "light_detection" in self.model.functions and (
            setting == DeviceStatus.ON or (setting is None and self._light_detection_reported)
        ):
            raise DisplayInterlockError("Light detection must be off before display control")
        return await self._switch("setDisplay", mode, "display_set_status")

    async def set_mode(self, mode, confirmation_window=CONFIRMATION_WINDOW):
        if mode == "manual":
            # The stored level, also when the running one is 0 or unknown.
            return await self.set_fan_speed(self.state.fan_set_level or self.model.levels[0])
        if mode in ("auto", ECO) and ECO in self.model.modes:
            sent = await self._send_auto(mode, confirmation_window)
        else:
            sent = await self._send_work_mode(mode)
        if sent:
            self.state.mode = mode
            self.state.device_status = DeviceStatus.ON
        return sent

    async def _send_auto(self, mode, confirmation_window):
        """Auto and ECO are one work mode with two profiles: up to two requests.

        The work mode is always sent: the state shown can be minutes old. If
        the second request fails nothing is repeated or undone, and the state stays as read.
        """
        profile = None
        if mode == ECO:
            profile = ECO
        elif self.eco.sent or self.state.auto_preference_type == ECO:
            profile = "default"  # any other profile was chosen in the app: left alone
        if not await self._send_work_mode("auto"):
            return False
        if profile is not None:
            await self._send_profile(profile, confirmation_window)
        return True

    async def _send_work_mode(self, mode):
        payload = mode_payload(mode, self.model)
        response = await self.call_bypassv2_api("setPurifierMode", payload)
        return Helpers.process_dev_response(_LOGGER, "set_mode", self, response) is not None

    async def _send_profile(self, profile, confirmation_window):
        state = self.state
        command = commands.profile(self.model, profile, state.auto_room_size or 0)
        eco = self.eco
        previous = eco.sent, eco.before, eco.deadline
        if profile == ECO:
            # Before the answer: a lost one does not mean that ECO was not set.
            eco.sent, eco.before = True, state.auto_preference_type
            eco.deadline = self.clock() + confirmation_window
        try:
            await self.guarded_request(*command)
        except VeSyncError as err:
            self.refused_function = ECO  # `default` too: it only undoes ECO
            if self._refused(err):
                eco.sent, eco.before, eco.deadline = previous
            raise
        if profile != ECO:
            eco.sent = False

    def _refused(self, err):
        """Whether the cloud said no, as opposed to an answer lost or unreadable."""
        if isinstance(err, (VeSyncLoginError, VeSyncTokenError, VeSyncRateLimitError)):
            return True
        return isinstance(err, VeSyncAPIResponseError) and is_refusal(self.last_response)

    async def set_fan_angle(self, degrees):
        command = commands.angle(self.model, degrees)
        if self.state.device_status != DeviceStatus.ON:
            raise PowerRequiredError("The vent angle requires an already-on purifier")
        await self.guarded_request(*command)
        self.state.fan_rotate_angle = degrees
        return True

    async def set_native_timer(self, minutes, confirmation_window=CONFIRMATION_WINDOW):
        """Start the off timer, or cancel it with zero. Neither is ever sent again."""
        if minutes == 0 and type(minutes) in (int, float):
            return await self._cancel_native_timer(confirmation_window)
        payload = timer_payload(minutes)
        timer = self.native_timer
        if timer.waiting or timer.running or not timer.available:
            raise VeSyncAPIResponseError("A native timer is active, awaited or unknown")
        if self.state.device_status != DeviceStatus.ON:
            raise VeSyncAPIResponseError("Native timer requires an on purifier")
        # The status can be minutes old: a timer started in the app, or before a reload, is
        # only in the list. Two timers could not be cancelled from here.
        found = await self._listed_timer(VeSyncAPIResponseError)
        if found is not None:
            timer.show_listed(found, confirmation_window)
            raise TimerActiveError("The purifier already lists an off timer")
        timer.expect_created(payload["total"], confirmation_window)
        response = await self._timer_write("addTimerV2", payload)
        try:
            timer_id = creation_id(response)
        except ValueError:
            timer_id = None  # accepted all the same: looked up if it has to be cancelled
        timer.acknowledge(timer_id)
        return True

    async def _cancel_native_timer(self, confirmation_window):
        timer = self.native_timer
        if timer.cancelling:
            raise VeSyncAPIResponseError("Native timer state is awaiting confirmation")
        timer_id, found = timer.timer_id, None
        if timer_id is None or timer.doubtful:
            # Started in the app, or before a restart: the status has no identifier. Ours can
            # also have been replaced in the app, unless the last status says otherwise.
            found = await self._listed_timer(TimerNotFoundError)
            if found is None:
                if timer.running:
                    raise TimerNotFoundError("The purifier lists no native timer")
                return True
            timer_id = found["id"]
        timer.expect_cancelled(confirmation_window, found)
        await self._timer_write("delTimerV2", {"id": timer_id})
        timer.acknowledge()
        return True

    async def _listed_timer(self, error):
        """The off timer in the purifier, or None; ``error`` if the list says neither."""
        try:
            response = await self.guarded_request("getTimerV2", {})
        except UnknownAnswer as err:
            _LOGGER.warning("%s", err)  # pyvesync 3.4.2 logs the refusal without its code
            # Seen 0.2 s after switching on. Only this read is sent again, once.
            await sleep(LIST_RETRY_DELAY)
            response = await self.guarded_request("getTimerV2", {})
        try:
            return parse_timer(response)
        except ValueError:
            raise error("Unsupported native timer list") from None

    async def _timer_write(self, method, data):
        """The expectation is set before: a lost answer does not mean that nothing happened."""
        try:
            return await self.guarded_request(method, data)
        except VeSyncError as err:
            if self._refused(err):
                self.native_timer.refused()
            raise


class CorePurifier(VeSyncAirBypass):
    """The pyvesync class of the Core, able to read every state it can set."""

    __slots__ = ()

    def _set_purifier_state(self, result):
        # pyvesync reads the night light as on or off: "dim" made the status unreadable.
        night_light, result.night_light = result.night_light, None
        super()._set_purifier_state(result)
        # What this status does not say is unknown, not what was shown before.
        self.state.nightlight_status = NightlightModes(night_light) if night_light else None
        if result.configuration is None:
            self.state.display_set_status = None
        if result.levelNew is None:
            self.state.fan_set_level = result.level or 0


class SproutPurifier(VeSyncAirSprout):
    """The pyvesync class of the Sprout, with every requested write sent.

    pyvesync answers True without sending when the state shown already matches, and that
    state can be minutes old.
    """

    async def _switch(self, method, data, field, enabled):
        response = await self.call_bypassv2_api(method, data)
        if Helpers.process_dev_response(_LOGGER, method, self, response) is None:
            return False
        setattr(self.state, field, DeviceStatus.from_bool(enabled))
        self.state.connection_status = ConnectionStatus.ONLINE
        return True

    async def toggle_switch(self, toggle=None):
        if toggle is None:
            toggle = self.state.device_status != DeviceStatus.ON
        data = {"powerSwitch": int(toggle), "switchIdx": 0}
        return await self._switch("setSwitch", data, "device_status", toggle)

    async def toggle_display(self, mode):
        data = {"screenSwitch": int(mode)}
        return await self._switch("setDisplay", data, "display_set_status", mode)
