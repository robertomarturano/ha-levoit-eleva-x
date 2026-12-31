# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Our purifier adapters and the manager that picks one per exact type.

No global change to the pyvesync device maps.
"""

import logging
import time
from contextvars import ContextVar

from aiohttp import ClientError
from mashumaro.exceptions import InvalidFieldValue, MissingField
from pyvesync import VeSync
from pyvesync.base_devices.purifier_base import PurifierState
from pyvesync.const import ConnectionStatus, DeviceStatus, PurifierFeatures
from pyvesync.device_map import PurifierMap, get_purifier
from pyvesync.devices.vesyncpurifier import VeSyncAirBaseV2
from pyvesync.utils.errors import (
    ErrorCodes,
    ErrorTypes,
    VeSyncAPIResponseError,
    VeSyncAPIStatusCodeError,
    VeSyncLoginError,
    VeSyncRateLimitError,
    VeSyncServerError,
    VeSyncTokenError,
)

from .client_identity import (
    request_with_current_auth,
    request_with_identity,
    request_with_trace_id,
)
from .eleva_protocol import (
    TURBO_LEVEL,
    DisplayInterlockError,
    display_control_allowed,
    list_props,
    list_states,
    mode_payload,
    speed_payload,
    switch_payload,
)
from .guarded import NATIVE_WRITE, ExpiredTokenWrite, GuardedRequests
from .library_purifier import CorePurifier, LibraryPurifierV2, SproutPurifier
from .mapped import MAPPING_WRITE, MappedWrites
from .native_audio import AudioMuteControl, NativeAudioState
from .native_timer import NativeTimerState, creation_id, timer_payload
from .pet_purifier import PetOdorPurifier
from .unknown import UnknownPurifier, is_unknown_candidate
from .vesync import commands
from .vesync.models import MODELS, Family, get_model
from .vesync.status import parse_status

_LOGGER = logging.getLogger(__name__)
LIST_ENDPOINT = "/cloud/v1/deviceManaged/devices"
LOGIN_ENDPOINTS = ("/authByPWDOrOTM", "/loginByAuthorizeCode4Vesync")
# The exact types of our table; everything else is never controlled.
EXACT_MODELS = frozenset(MODELS)


def purifier_map(model):
    """What pyvesync needs to know of a type missing from its own maps."""
    features = [PurifierFeatures.AIR_QUALITY]
    if "light_detection" in model.functions:
        features.append(PurifierFeatures.LIGHT_DETECT)
    return PurifierMap(
        class_name="VeSyncAirBaseV2",
        dev_types=[model.device_type],
        device_alias=model.name,  # required since pyvesync 3.5
        model_name=model.name,
        model_display=model.name,
        setup_entry=model.device_type.rsplit("-", 1)[0],
        modes=list(model.modes),
        fan_levels=list(model.levels),
        features=features,
    )


LIST_STATE_FIELDS = (
    ("workMode", "mode"),
    ("manualSpeedLevel", "fan_set_level"),
    ("fanSpeedLevel", "fan_level"),
    ("PM1", "pm1"),
    ("PM25", "pm25"),
    ("PM10", "pm10"),
    ("AQI", "aqi"),
    ("AQLevel", "air_quality_level"),
)
# What the list can say of an Eleva, besides the values above, is the power.
LISTED_FIELDS = frozenset({"device_status", *(name for _, name in LIST_STATE_FIELDS)})


# Slow air values: both sources repeat old ones, so the last one that changed wins.
AIR_FIELDS = ("PM1", "PM25", "PM10", "AQI", "AQLevel")


class ElevaState(PurifierState):
    __slots__ = (
        "carbon_filter_life",
        "pre_filter_life",
        "filter_remaining_days",
        "aqi",
        "quiet_period",
    )

    def __init__(self, device, details, feature_map):
        super().__init__(device, details, feature_map)
        self.carbon_filter_life = None
        self.pre_filter_life = None
        self.filter_remaining_days = None
        self.aqi = None
        self.quiet_period = None


class Eleva300X(AudioMuteControl, GuardedRequests, MappedWrites, VeSyncAirBaseV2):
    """Every Eleva type. Reads and commands are verified on the 300X EU only.

    On that type an unexpected status is an error; on the others the value is unknown.
    """

    __slots__ = (
        "model",
        "_list_power",
        "_list_fields",
        "last_list_power",
        "last_details_power",
        "power_source",
        "reported_control_states",
        "reported_fan_level",
        "native_timer",
        "native_audio",
        "raw_status",
        "raw_list_prop",
        "room_lit",
        "_air_seen",
    )

    def __init__(self, details, manager):
        self.model = MODELS[details.deviceType]
        feature_map = purifier_map(self.model)
        super().__init__(details, manager, feature_map)
        self.state = ElevaState(self, details, feature_map)
        self._list_power = None
        self._list_fields = {}
        self.last_list_power = None
        self.last_details_power = None
        self.power_source = "details"
        self.reported_control_states = {}
        self.reported_fan_level = None
        self.native_timer = NativeTimerState()
        self.native_audio = NativeAudioState()
        # Raw cloud fields for mapping: last VALID status result, this cycle's list prop.
        self.raw_status = None
        self.room_lit = None
        self.raw_list_prop = None
        # Last air values received from each source, to tell which one moved.
        self._air_seen = {}

    async def get_details(self):
        try:
            response = await self.call_bypassv2_api("getPurifierStatus")
        finally:  # not before: an action during the read would be dropped
            self.native_audio.invalidate()
        outer = self._valid_result(response, "get_details")
        if outer is None:
            raise VeSyncAPIResponseError("Invalid Eleva status acknowledgement")
        raw = outer.get("result")
        try:
            status = parse_status(self.model, raw)
        except ValueError:
            raise VeSyncAPIResponseError("Invalid Eleva state schema") from None
        # Consume a list snapshot only once, from this refresh cycle. A failed status read
        # leaves it for apply_list_snapshot; the next list read replaces it anyway.
        listed_power, self._list_power = self._list_power, None
        listed_fields, self._list_fields = self._list_fields, {}
        self.raw_status = raw
        state = self.state
        self.last_details_power = DeviceStatus.from_bool(status.power)
        self.last_list_power = listed_power
        self.power_source = "device_list" if listed_power is not None else "details"
        state.device_status = (
            DeviceStatus(listed_power) if listed_power is not None else self.last_details_power
        )
        state.mode = status.mode
        state.fan_level = self.reported_fan_level = status.level_now
        state.fan_set_level = status.level_set
        state.filter_life = status.filter_life
        state.carbon_filter_life = status.carbon_filter_life
        state.pre_filter_life = status.pre_filter_life
        state.filter_remaining_days = status.filter_remaining_days
        air = (status.pm1, status.pm25, status.pm10, status.aqi, status.air_level)
        self._apply_list_fields(listed_fields, dict(zip(AIR_FIELDS, air, strict=True)))
        state.child_lock = status.child_lock

        def accessory_status(value):
            return None if value is None else DeviceStatus.from_bool(value)

        state.display_status = accessory_status(status.display_now)
        state.display_set_status = accessory_status(status.display)
        state.light_detection_switch = accessory_status(status.light_detection)
        state.light_detection_status = accessory_status(status.ambient_light)
        self.room_lit = status.room_lit
        state.quiet_period = status.quiet_period
        # roomSize/efficientModeTimeRemain are absent in the observed EU response.
        preference = raw.get("autoPreference")
        state.auto_preference_type = (
            preference.get("autoPreferenceType") if isinstance(preference, dict) else None
        )
        state.auto_room_size = None
        self.reported_control_states = {
            field: None if value is None else int(value)
            for field, value in {
                "childLockSwitch": status.child_lock,
                "screenSwitch": status.display,
                "lightDetectionSwitch": status.light_detection,
                "buzzerSwitch": status.mute,
            }.items()
        }
        if state.device_status == DeviceStatus.ON and self.last_details_power == DeviceStatus.ON:
            self.native_audio.observe(self.reported_control_states["buzzerSwitch"])
        state.connection_status = ConnectionStatus.ONLINE

    def apply_list_snapshot(self):
        """List-only cycle: overlay this refresh's list snapshot on the last status read."""
        listed_power, self._list_power = self._list_power, None
        listed_fields, self._list_fields = self._list_fields, {}
        if listed_power is None:
            return None
        self.last_list_power = listed_power
        self.power_source = "device_list"
        self.state.device_status = DeviceStatus(listed_power)
        self._apply_list_fields(listed_fields)
        # The state fields this list read actually refreshed, for command confirmation.
        return {"device_status"} | {
            attribute for field, attribute in LIST_STATE_FIELDS if field in listed_fields
        }

    def _air_changed(self, source, values):
        """True when ``source`` reports other air values than at its previous read."""
        changed = self._air_seen.get(source) != values
        self._air_seen[source] = values
        return changed

    def _apply_list_fields(self, fields, status=None):
        """The device list is fresher than getPurifierStatus for these fields.

        Not for the air values: the list repeats them for 12-20 minutes while the status
        moves every ~3. They follow, as one group, the source that changed last;
        the list wins when both changed. ``status`` is None in a list-only cycle.
        """
        state = self.state
        air = {field: fields[field] for field in AIR_FIELDS if field in fields}
        # A cycle without list values must not make the same old ones look new afterwards.
        list_changed = bool(air) and self._air_changed("list", air)
        attributes = dict(LIST_STATE_FIELDS)
        if status is not None:
            values = {field: status.get(field) for field in AIR_FIELDS}
            if self._air_changed("status", values) or list_changed or not air:
                for field, value in values.items():
                    setattr(state, attributes[field], value)
        for field, attribute in LIST_STATE_FIELDS:
            if field in fields and (field not in AIR_FIELDS or list_changed):
                setattr(state, attribute, fields[field])
        if "fanSpeedLevel" in fields:
            self.reported_fan_level = fields["fanSpeedLevel"]

    async def read_native_timer(self):
        # Timer failure must not invalidate independently successful main status.
        previous_response = self.last_response
        previous_connection = self.state.connection_status
        try:
            try:
                response = await self.guarded_request("getTimerV2", {})
            finally:  # not before, as in get_details
                self.native_timer.invalidate()
            try:
                self.native_timer.observe(response)
            except ValueError:
                raise VeSyncAPIResponseError("Invalid native timer state") from None
        finally:
            self.last_response = previous_response
            self.state.connection_status = previous_connection

    async def set_native_timer(self, minutes, confirmation_window=150):
        # Validate before any I/O; zero is an explicit native cancellation action.
        if minutes == 0 and type(minutes) in (int, float):
            payload = None
        else:
            payload = timer_payload(minutes)
        await self.read_native_timer()
        current = self.native_timer.timer
        if self.native_timer.pending and current is None:
            raise VeSyncAPIResponseError("Native timer state is awaiting confirmation")
        if payload is None:
            if current is None:
                return True
            method, data = "delTimerV2", {"id": current["id"]}
        else:
            if current is not None:
                raise VeSyncAPIResponseError("Stop the active native timer first")
            if self.state.device_status != DeviceStatus.ON:
                raise VeSyncAPIResponseError("Native timer requires an on purifier")
            method, data = "addTimerV2", payload
        read = self.native_timer.available, self.native_timer.timer
        self.native_timer.invalidate()
        try:
            response = await self.guarded_request(method, data)
            timer_id = creation_id(response) if payload is not None else None
        except ExpiredTokenWrite:
            # Not carried out: what was just read still holds, and a retry can be pressed.
            self.native_timer.available, self.native_timer.timer = read
            raise
        except ValueError:
            self.native_timer.result = "not_confirmed"
            raise VeSyncAPIResponseError("Invalid native timer acknowledgement") from None
        self.native_timer.acknowledge(
            timer_id, payload["total"] if payload is not None else None, confirmation_window
        )
        return True

    async def _send(self, method, data):
        response = await self.call_bypassv2_api(method, data)
        if self._valid_result(response, method) is None:
            return False
        self.state.connection_status = ConnectionStatus.ONLINE
        return True

    async def toggle_switch(self, toggle=None):
        if toggle is None:
            toggle = self.state.device_status != DeviceStatus.ON
        if await self._send("setSwitch", switch_payload("setSwitch", toggle, self.model)):
            self.state.device_status = DeviceStatus.from_bool(toggle)
            return True
        return False

    async def set_fan_speed(self, speed=None):
        if speed is None:  # the Manual preset: from Turbo, the speed just below it
            speed = min(self.state.fan_set_level or 1, TURBO_LEVEL - 1)
        payload = speed_payload(speed, self.model)
        if self.state.device_status != DeviceStatus.ON and not await self.toggle_switch(True):
            return False
        if await self._send("setLevel", payload):
            self.state.fan_level = self.state.fan_set_level = speed
            self.state.mode = "manual"
            return True
        return False

    async def set_mode(self, mode):
        payload = mode_payload(mode, self.model)
        if mode == "manual":
            return await self.set_fan_speed(self.state.fan_set_level or 1)
        if self.state.device_status != DeviceStatus.ON and not await self.toggle_switch(True):
            return False
        if await self._send("setPurifierMode", payload):
            self.state.mode = mode
            return True
        return False

    async def toggle_child_lock(self, toggle=None):
        if toggle is None:
            toggle = not self.state.child_lock
        if await self._send("setChildLock", switch_payload("setChildLock", toggle, self.model)):
            self.state.child_lock = toggle
            return True
        return False

    @property
    def mute_allowed(self):
        """In Sleep the app disables it and the purifier answers 11018000."""
        return self.state.mode != "sleep"

    def display_allowed(self, *, pending=False):
        """Not in Sleep; light detection known and off, on the models that have it."""
        if self.state.mode == "sleep":
            return False
        return "light_detection" not in self.model.functions or display_control_allowed(
            self.reported_control_states.get("lightDetectionSwitch"), pending=pending
        )

    async def toggle_display(self, mode):
        payload = switch_payload("setDisplay", mode, self.model)
        if not self.display_allowed():
            raise DisplayInterlockError(
                "Light detection must be confirmed off before display control"
            )
        if "light_detection" in self.model.functions:
            await self._confirm_light_detection_off()
        if await self._send("setDisplay", payload):
            self.state.display_set_status = DeviceStatus.from_bool(mode)
            return True
        return False

    async def _confirm_light_detection_off(self):
        field = "lightDetectionSwitch"
        response = await self.guarded_request("getPurifierStatus", {})
        raw = response["result"].get("result")
        value = raw.get(field) if isinstance(raw, dict) else None
        known = type(value) is int and value in (0, 1)
        self.reported_control_states[field] = value if known else None
        self.state.light_detection_switch = DeviceStatus.from_int(value) if known else None
        if not display_control_allowed(value):
            raise DisplayInterlockError("Fresh light-detection state blocks display control")

    async def toggle_light_detection(self, toggle=None):
        if toggle is None:
            toggle = self.state.light_detection_switch != DeviceStatus.ON
        payload = switch_payload("setLightDetection", toggle, self.model)
        if await self._send("setLightDetection", payload):
            self.state.light_detection_switch = DeviceStatus.from_bool(toggle)
            return True
        return False

    async def set_quiet_period(self, option, status):
        """Never sent again and never turns the purifier on; ``status`` has the stored times."""
        method, data = commands.quiet_period(self.model, option, status)
        if (await self.send_mapping_command(method, data)).accepted:
            self.state.quiet_period = option
            return True
        return False


# The other families keep the pyvesync class: it knows their types, and LAP-C401S-WAEA is
# matched to its Core 400S map by name, which the table confirms.
ADAPTERS = {
    Family.ELEVA: Eleva300X,
    Family.EVEREST: LibraryPurifierV2,
    Family.VITAL: LibraryPurifierV2,
    Family.PET: PetOdorPurifier,
    Family.CORE: CorePurifier,
    Family.SPROUT: SproutPurifier,
}


def _field(obj, name):
    if isinstance(obj, dict):
        return obj.get(name)
    return getattr(obj, name, None)


def _int_code(container):
    code = _field(container, "code")
    return code if type(code) is int else None


def _is_write(api, request):
    """Whether a request is a command to a purifier, and not a read or a sign-in."""
    if "/deviceManaged/" not in api or api == LIST_ENDPOINT:
        return False
    method = _field(_field(request, "payload"), "method") or _field(request, "method")
    return not str(method).startswith(("get", "deviceDetail"))


def _is_accepted(response):
    result = _field(response, "result")
    return _int_code(response) == 0 and _int_code(result) in (0, None)


def _observe(session, subs, api, request, started, duration, response, status, error):
    """Feed one cloud call to the support session; never raises."""
    try:
        payload = _field(request, "payload")
        bypass = api.endswith("/bypassV2")
        method = _field(payload, "method") if bypass else None
        if api == LIST_ENDPOINT:
            method = "devices"
        outer = _int_code(response) if isinstance(response, dict) else None
        result = response.get("result") if isinstance(response, dict) else None
        inner = _int_code(result) if isinstance(result, dict) else None
        session.record_request(started, api, method, duration, status, outer, inner, error)
    except Exception:  # noqa: BLE001
        _LOGGER.debug("Support observer failed to record a request", exc_info=True)
        return
    ok = error is None and isinstance(response, dict)
    try:
        if api == LIST_ENDPOINT:
            items = result.get("list") if ok and outer == 0 and isinstance(result, dict) else None
            if isinstance(items, list):
                items = [i for i in items if isinstance(i, dict)]
                subs.update({i.get("cid"): i.get("subDeviceNo") for i in items})
                session.record_device_list(started, items)
        elif bypass and isinstance(method, str):
            cid = _field(request, "cid")
            sub = _field(payload, "subDeviceNo")
            if sub is None:
                sub = _field(request, "subDeviceNo")
            if sub is None:
                # Status requests carry no sub-device number; reuse the list's.
                sub = subs.get(cid)
            raw_key = f"{cid}:{sub}"
            if method == "getPurifierStatus":
                inner_result = result.get("result") if isinstance(result, dict) else None
                if ok and outer == 0 and inner == 0 and isinstance(inner_result, dict):
                    session.record_status(started, raw_key, inner_result)
            elif method == "getTimerV2":
                inner_result = result.get("result") if isinstance(result, dict) else None
                if ok and outer == 0 and inner == 0 and isinstance(inner_result, dict):
                    session.record_timer(started, raw_key, inner_result)
            elif method.startswith(("set", "add", "del")):
                # Rejected or failed writes are recorded too, with the codes found.
                session.record_command(
                    started, raw_key, method, _field(payload, "data"), outer, inner
                )
    except Exception:  # noqa: BLE001
        _LOGGER.debug("Support observer failed to record a snapshot", exc_info=True)


# Not a refusal: no answer, a busy or faulty server, an answer that cannot be read.
TEMPORARY_LOGIN_ERRORS = (
    ClientError,
    TimeoutError,
    InvalidFieldValue,
    MissingField,
    VeSyncAPIResponseError,
    VeSyncAPIStatusCodeError,
    VeSyncRateLimitError,
    VeSyncServerError,
)
# True after the login was renewed for the request in progress.
_RENEWED: ContextVar[bool] = ContextVar("login_renewed", default=False)


def _check_login_answer(api, response):
    """Raise when a login step is refused with a code.

    pyvesync can fail on the rest of such an answer and report it as unreadable, which would
    be tried again. It raises busy, rate limit and token codes before this, and needs the
    answer of another region to go on.
    """
    code = _int_code(response) if isinstance(response, dict) else None
    if (
        api.endswith(LOGIN_ENDPOINTS)
        and code not in (None, 0)
        and ErrorCodes.get_error_info(code).error_type != ErrorTypes.CROSS_REGION
    ):
        raise VeSyncLoginError(f"Login refused with code {code}")


def temporary_fault(err):
    """The temporary fault that a login error is or hides, None for a real refusal.

    Each pyvesync version wraps it in other errors, at another depth; a rate limit wins.
    """
    found = None
    while err is not None:
        if isinstance(err, VeSyncRateLimitError):
            return err
        if found is None and isinstance(err, TEMPORARY_LOGIN_ERRORS):
            found = err
        err = err.__cause__
    return found


class PurifierManager(VeSync):
    """Let upstream build the devices, then put our adapter in place by exact type."""

    def __init__(self, *args, client_name="HA-admin", **kwargs):
        super().__init__(*args, **kwargs)
        self.client_name = client_name
        self._listed_states = {}
        self._listed_props = {}
        self._online = frozenset()  # devices online in the last list that could be read
        self.support_session = None
        self._support_subs = {}
        self.writes = 0  # purifier commands sent, and the ones the cloud took
        self.accepted_writes = 0

    async def _reauthenticate(self, *args):
        # pyvesync normally replays token-rejected requests; native writes never replay.
        saved = self.auth._token, self.auth._account_id
        if None in saved:  # the login itself was answered with a token error
            raise VeSyncTokenError("Automatic login refused")
        if NATIVE_WRITE.get() or MAPPING_WRITE.get():
            raise ExpiredTokenWrite("Token expired on a write that is not sent again")
        if _RENEWED.get():  # pyvesync 3.4 and 3.5 would go on without end
            raise VeSyncTokenError("The new token was refused too")
        # From pyvesync 3.6 more than three renewals in five minutes would end as a refusal.
        self._api_attempts = 0
        try:
            renewed = await super()._reauthenticate(*args)
            _RENEWED.set(True)
            return renewed
        except BaseException as err:
            # Only a real refusal may leave the account signed out: after anything temporary
            # (timeout, busy server, rate limit) the next poll must be able to try again.
            # Up to pyvesync 3.5 the credentials are deleted before the new login,
            # later they are kept: here the outcome is the same with all of them.
            refused = isinstance(err, (VeSyncLoginError, VeSyncTokenError))
            fault = temporary_fault(err)
            if refused and fault is None:
                self.auth.clear_credentials()
                self.enabled = False
                raise
            self.auth._token, self.auth._account_id = saved
            self.enabled = True
            if isinstance(fault, VeSyncRateLimitError):
                raise VeSyncRateLimitError from None
            if refused:
                raise VeSyncServerError("Automatic login failed temporarily") from None
            raise

    async def async_call_api(self, api, *args, **kwargs):
        def prepare(request):
            request = request_with_identity(request, self.client_name)
            if api.startswith("/cloud/"):
                request = request_with_current_auth(request, self.auth)
            if api.endswith("/bypassV2"):
                # Same format the library intends: the current second.
                request = request_with_trace_id(request, str(int(time.time())))
            return request

        if "json_object" in kwargs:
            kwargs["json_object"] = prepare(kwargs["json_object"])
        elif len(args) > 1:
            args = (args[0], prepare(args[1]), *args[2:])
        is_list = api == LIST_ENDPOINT
        write = _is_write(api, kwargs.get("json_object", args[1] if len(args) > 1 else None))
        self.writes += write
        if is_list:
            self._listed_states = {}
            self._listed_props = {}
        session = self.support_session
        if session is not None:
            request = kwargs.get("json_object", args[1] if len(args) > 1 else None)
            started, clock = time.time(), time.monotonic()
        renewed = _RENEWED.set(_RENEWED.get())
        try:
            response, status = await super().async_call_api(api, *args, **kwargs)
            _check_login_answer(api, response)
            self.accepted_writes += write and _is_accepted(response)
        except Exception as exc:
            if session is not None:
                _observe(
                    session,
                    self._support_subs,
                    api,
                    request,
                    started,
                    time.monotonic() - clock,
                    None,
                    None,
                    type(exc).__name__,
                )
            raise
        finally:
            _RENEWED.reset(renewed)
        if session is not None:
            _observe(
                session,
                self._support_subs,
                api,
                request,
                started,
                time.monotonic() - clock,
                response,
                status,
                None,
            )
        if is_list:
            self._listed_states = list_states(response)
            self._listed_props = list_props(response)
        return response, status

    def listed_online(self, device):
        """Whether the last device list that could be read holds this device as online."""
        return (device.cid, device.sub_device_no) in self._online

    def process_devices(self, response):
        result = super().process_devices(response)
        self._online = frozenset(self._listed_props)
        existing = {(d.cid, d.sub_device_no): d for d in self.devices}
        for details in response.result.list:
            key = (details.cid, details.subDeviceNo)
            model = get_model(details.deviceType)
            if model is None:
                self._process_unknown(details, existing)
                continue
            current = existing[key] = self._adapted(details, model, existing.get(key))
            if (
                not isinstance(current, (Eleva300X, LibraryPurifierV2))
                or current.model is not model
            ):
                continue
            current.raw_list_prop = self._listed_props.get(key)
            if isinstance(current, Eleva300X):
                current.device_name = details.deviceName
                listed = self._listed_states.get(key) or {}
                current._list_power = listed.get("power")
                current._list_fields = {k: v for k, v in listed.items() if k != "power"}
        return result

    def _adapted(self, details, model, current):
        """The device of an accepted type: our adapter once, or what pyvesync built.

        pyvesync builds nothing for a type it does not know, or its nearest match.
        """
        adapter = ADAPTERS.get(model.family)
        # An Eleva is never displaced by another list item with the same identity.
        if adapter is None or isinstance(current, (adapter, Eleva300X)):
            return current
        if current is not None:
            self.devices.discard(current)
        if adapter is Eleva300X:
            device = Eleva300X(details, self)
        else:
            known = get_purifier(model.device_type)
            exact = known is not None and model.device_type in known.dev_types
            device = adapter(details, self, known if exact else purifier_map(model))
        self.devices.add(device)
        return device

    def _process_unknown(self, details, existing):
        """Create or reuse a read-only adapter; it is admitted only after a valid status."""
        item = {"deviceType": details.deviceType, "configModule": details.configModule}
        if not is_unknown_candidate(item, EXACT_MODELS):
            return
        key = (details.cid, details.subDeviceNo)
        current = existing.get(key)
        # Never displace a device of an exact supported type that shares the identity.
        if current is not None and current.device_type in EXACT_MODELS:
            return
        if not isinstance(current, UnknownPurifier):
            # Replaces a pyvesync fuzzy-fallback instance: compatibility is never inferred.
            if current is not None:
                self.devices.discard(current)
            current = UnknownPurifier(details, self)
            self.devices.add(current)
        current.device_name = details.deviceName
        current.raw_list_prop = self._listed_props.get(key)
