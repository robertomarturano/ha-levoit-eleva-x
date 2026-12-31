# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Keep private data out of the Home Assistant log.

A detailed log is what users attach to a public issue. With it on, pyvesync writes every
request and answer and masks only a few fields, not MAC addresses, device IDs, names or the
sign-in code. Those records are written again here with the rules of the support reports, and
records with nothing useful but private data are dropped. The lines that name a purifier keep
its type instead, at every level.
"""

import json
import logging
import re

from .support_privacy import MAX_DEPTH, PATTERNS_IN_TEXT, is_identifier, sanitize

PRIVATE_LINES = (
    "Device info:",
    "Login successful for user:",
    "Re-authentication successful for user:",
    "Error parsing auth response:",
    "Error parsing login response:",
)
# Lines of pyvesync with the name given to a device -> its place among the arguments.
_NAMED = {
    "%s for %s API from %s returned code: %s, message: %s": 0,
    "%s for %s API from %s returned DEVICE OFFLINE code: %s, message: %s": 0,
    "%s for %s API from %s returned error code: %s, error type: %s, message: %s": 0,
    "%s (%s - %s) returned an invalid response format in %s method: %s": 0,
    "%s (%s) - %s %s returned error code %s in response with msg: %s": 2,
    "Error parsing %s %s %s response with data model %s": 1,
    "Added device %s - %s to container.": 0,
    "Skipping device %s (%s): %s": 0,
    "Removing stale device %s": 0,
    "Device %s has error code %s with message: %s": 0,
    "Device %s has no firmware updates available": 0,
}
# From pyvesync 3.6: an error with the text of the library, then " - " or " (" and the cloud's.
_LOGIN_ERROR = "Re-login failed: %s"
# A filter works only on the logger that writes: every module of the library that has one.
LIBRARY_LOGGERS = tuple(
    f"pyvesync.{name}"
    for name in (
        "auth",
        "device_container",
        "vesync",
        "vesynchome",
        "utils.colors",
        "utils.helpers",
        "base_devices.bulb_base",
        "base_devices.fan_base",
        "base_devices.fryer_base",
        "base_devices.humidifier_base",
        "base_devices.outlet_base",
        "base_devices.purifier_base",
        "base_devices.switch_base",
        "base_devices.thermostat_base",
        "base_devices.vesyncbasedevice",
        "devices.vesyncbulb",
        "devices.vesyncfan",
        "devices.vesynchumidifier",
        "devices.vesynckitchen",
        "devices.vesyncoutlet",
        "devices.vesyncpurifier",
        "devices.vesyncswitch",
        "devices.vesyncthermostat",
    )
)
# Ours that the library writes to when an answer is refused.
_OWN_LOGGERS = tuple(f"{__package__}.{name}" for name in ("guarded", "library_purifier"))
_NOT_JSON = "Error parsing response body:"
# A body that is JSON but only text: printed without quotes.
_TEXT_BODY = re.compile(r"(?s)((?:Request|Response) Body:\s+)(?!None)\S.*")


def clean(text: str) -> str:
    """A record with every JSON object in it redacted; the rest of the lines stays."""
    head, marker, _ = text.partition(_NOT_JSON)
    if marker:
        return clean(head) + marker + " <redacted:text>"
    decoder, parts, position = json.JSONDecoder(), [], 0
    while (start := text.find("{", position)) >= 0:
        parts.append(_clean_words(text[position:start]))
        try:
            value, position = decoder.raw_decode(text, start)
        except ValueError:  # not an object: what follows cannot be told apart
            return "".join(parts) + "<redacted:text>"
        # The answers are deep: twice the depth of a report.
        parts.append(json.dumps(sanitize(value, depth=-MAX_DEPTH), indent=2))
    return "".join(parts) + _clean_words(text[position:])


def _clean_words(text):
    for kind, pattern in PATTERNS_IN_TEXT:
        text = pattern.sub(f"<redacted:{kind}>", text)
    text = re.sub(r"\S+", lambda word: "<redacted>" if is_identifier(word[0]) else word[0], text)
    return _TEXT_BODY.sub(r"\1<redacted:text>", text)


def clean_record(record: logging.LogRecord) -> bool:
    """Logging filter: clean the record in place, or drop it."""
    try:
        template = str(record.msg)
        if template.startswith(PRIVATE_LINES):
            return False
        place = _NAMED.get(template)
        if place is not None and isinstance(record.args, tuple):
            args = list(record.args)
            args[place] = "Device"
            if template.endswith(": %s"):  # the text of the library, then " - " and the cloud's
                args[-1] = str(args[-1]).partition(" - ")[0]
            record.args = tuple(args)
        if template == _LOGIN_ERROR and isinstance(record.args, tuple):
            record.args = tuple(re.split(r" - | \(", str(arg))[0] for arg in record.args)
        message = record.getMessage()
        cleaned = clean(message)
        if cleaned != message:
            record.msg, record.args = cleaned, None
        if record.exc_info:  # the text of an exception can hold what the cloud answered
            kind = record.exc_info[0].__name__ if record.exc_info[0] else "no exception"
            record.msg, record.args = f"{record.getMessage()} ({kind})", None
            record.exc_info = record.exc_text = None
    except Exception:  # noqa: BLE001 - a log line must never stop a command, nor leak
        return False
    return True


def install() -> None:
    """Filter the loggers concerned; calling it again changes nothing."""
    for name in LIBRARY_LOGGERS + _OWN_LOGGERS:
        logging.getLogger(name).addFilter(clean_record)
