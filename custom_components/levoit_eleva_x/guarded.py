# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Strict request path shared by our adapters, for reads and writes that must be certain.

Only a zero code at both levels is a success; authentication and rate-limit answers raise.
Only reads are sent again after an automatic login; a write may have an effect twice, so it
never is: the manager checks ``NATIVE_WRITE`` and raises ``ExpiredTokenWrite`` instead. Must not import
``eleva`` (circular).
"""

import logging
from contextvars import ContextVar

from pyvesync.utils.errors import (
    ErrorTypes,
    VeSyncAPIResponseError,
    VeSyncLoginError,
    VeSyncRateLimitError,
    VeSyncTokenError,
)
from pyvesync.utils.helpers import Helpers

_LOGGER = logging.getLogger(__name__)

# True only while a guarded write is in flight.
NATIVE_WRITE: ContextVar[bool] = ContextVar("native_device_write", default=False)


# Answers that say no to the command itself. A lost, busy or offline answer does not.
_REFUSALS = (
    ErrorTypes.REQUEST_ERROR,
    ErrorTypes.DEVICE_ERROR,
    ErrorTypes.CONFIG_ERROR,
    ErrorTypes.UNKNOWN_ERROR,
)


def is_refusal(info) -> bool:
    """Whether the last answer says for certain that the command was not carried out."""
    return info is not None and info.error_type in _REFUSALS and info.device_online is not False


class ExpiredTokenWrite(VeSyncTokenError):
    """A write refused for an expired token and not sent again; the next read renews it."""


class UnknownAnswer(VeSyncAPIResponseError):
    """A read refused with a code that is in no table: nothing says that it would fail again."""


def _code(response):
    """A result code as it came; pyvesync 3.4.2 drops the ones it does not know."""
    value = response.get("code") if isinstance(response, dict) else None
    return value if type(value) is int else None


class GuardedRequests:
    """Mixin for purifier adapters."""

    __slots__ = ()

    def _valid_result(self, response, method):
        checked = Helpers.process_dev_response(_LOGGER, method, self, response)
        if not isinstance(checked, dict):
            return None
        outer = checked.get("result")
        if not isinstance(outer, dict) or outer.get("code") != 0:
            return None
        return outer

    async def guarded_request(self, method, data):
        """Send one request and return the whole response, or raise."""
        context = NATIVE_WRITE.set(not method.startswith("get"))
        try:
            response = await self.call_bypassv2_api(method, data)
        finally:
            NATIVE_WRITE.reset(context)
        checked = self._valid_result(response, method)
        info = self.last_response
        if info is not None:
            if info.error_type == ErrorTypes.AUTHENTICATION:
                raise VeSyncLoginError("Native control authentication failed")
            if info.error_type == ErrorTypes.TOKEN_ERROR:
                raise VeSyncTokenError("Native control authentication failed")
            if info.error_type == ErrorTypes.RATE_LIMIT:
                raise VeSyncRateLimitError
        if (
            checked is None
            or type(response.get("code")) is not int
            or response["code"] != 0
            or type(checked.get("code")) is not int
            or checked["code"] != 0
        ):
            if method.startswith("get"):
                self.last_response = None  # a failed read says nothing about the command
                if info is not None and info.error_type == ErrorTypes.UNKNOWN_ERROR:
                    inner = response.get("result") if isinstance(response, dict) else None
                    raise UnknownAnswer(
                        f"{method} refused with a code not in the known ones: "
                        f"outer code {_code(response)}, inner code {_code(inner)}"
                    )
            raise VeSyncAPIResponseError("Native control request failed")
        return response

    _timer_request = guarded_request  # historical name, kept for the timer tests
