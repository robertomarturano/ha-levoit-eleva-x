# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""Privacy layer for support reports: redaction and stable device pseudonyms."""

import hashlib
import hmac
import ipaddress
import re

MAX_DEPTH = 5
REDACTED_KEYS = frozenset(
    key.lower()
    for key in (
        "password",
        "token",
        "accountID",
        "accountId",
        "email",
        "cid",
        "uuid",
        "deviceId",
        "wifiMac",
        "macID",
        "mac",
        "ssid",
        "ip",
        "deviceName",
        "deviceImg",
        "timeZone",
        "traceId",
        "terminalId",
        "mobileId",
        "bizToken",
        "authorizeCode",
        "sensorId",
        "tk",
    )
)
# Identifier-like key fragments: long ones match anywhere in the key, short ones only at
# the edges of a camelCase/_/- segment, and "ip" only as a whole segment.
_KEY_FRAGMENTS = (
    "token",
    "secret",
    "auth",
    "password",
    "account",
    "user",
    "owner",
    "mail",
    "phone",
    "ssid",
    "wifi",
    "uuid",
    "name",
    "addr",
    "location",
    "trace",
    "terminal",
    "mobile",
    "home",
    "family",
    "shared",
    "zipcode",
    "postcode",
    "alias",
    "remark",
    "nick",
    "birth",
    "serial",
    "street",
)
_WHOLE_SEGMENTS = frozenset(("ip", "uid", "sn", "key", "lng", "city"))
_EDGE_FRAGMENTS = ("mac", "cid")
_PREFIX_FRAGMENTS = ("lat", "lon", "geo")
_SEGMENT = re.compile(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+")
# Model information and the protocol fields: kept as they are.
KNOWN_FIELDS = frozenset(
    key.lower()
    for key in (
        "configModule",
        "currentFirmVersion",
        "firmware",
        "deviceType",
        "model",
        "workMode",
        "powerSwitch",
        "manualSpeedLevel",
        "fanSpeedLevel",
        "PM1",
        "PM25",
        "PM10",
        "AQI",
        "AQLevel",
        "filterLifePercent",
        "carbonFilterLifePercent",
        "childLockSwitch",
        "screenSwitch",
        "screenState",
        "lightDetectionSwitch",
        "environmentLightState",
        "buzzerSwitch",
        "autoPreference",
        "autoPreferenceType",
        "roomSize",
        "connectionStatus",
    )
)
_ENUM_LIKE = re.compile(r"^[A-Za-z0-9_.:-]{0,32}$")
_VERSION_KEY = re.compile(r"(?i)firm|version")
_PATTERNS = (
    (
        "mac",
        re.compile(
            r"(?i)(?<![0-9a-f])(?:[0-9a-f]{2}[:-]){5}[0-9a-f]{2}(?![0-9a-f])|^[0-9a-f]{12}$"
        ),
    ),
    (
        "uuid",
        re.compile(
            r"(?i)(?<![0-9a-f])[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
            r"(?![0-9a-f])"
        ),
    ),
    ("email", re.compile(r"[^@\s]{1,64}@[^@\s]{1,255}\.[^@\s]+")),  # bounded: else quadratic
    ("hex", re.compile(r"(?i)^[0-9a-f]{16,}$|^(?=.*[0-9+/=])[A-Za-z0-9+/]{16,}={0,2}$")),
)
PATTERNS_IN_TEXT = _PATTERNS[:3]  # the ones that find their shape inside a longer text
_IPV4 = re.compile(r"(?<!\d)(?<!\d\.)(?:\d{1,3}\.){3}\d{1,3}(?!\d|\.\d)")
_BARE_MAC = re.compile(r"(?<![0-9A-Fa-f])[0-9A-Fa-f]{12}(?![0-9A-Fa-f])")
_LONG_HEX = re.compile(r"(?i)[0-9a-z]*[0-9a-f]{12,}[0-9a-z]*")
_IPV6 = re.compile(r"(?<![0-9A-Za-z:])[0-9A-Fa-f:]*:[0-9A-Fa-f:]*(?![0-9A-Za-z:])")


def is_sensitive_key(key):
    """True when a key names an identifier, a credential, a person, a place or a network."""
    if not isinstance(key, str):
        return False
    lowered = key.lower()
    if lowered in REDACTED_KEYS:
        return True
    if lowered in KNOWN_FIELDS:
        return False
    if any(fragment in lowered for fragment in _KEY_FRAGMENTS):
        return True
    segments = [s.lower() for s in _SEGMENT.findall(key)]
    for index, segment in enumerate(segments):
        if segment in _WHOLE_SEGMENTS or segment.startswith(_PREFIX_FRAGMENTS + _EDGE_FRAGMENTS):
            return True
        # "zip" alone is the archive word (kept); only "zip" + more is a postal code.
        if segment == "zip" and index + 1 < len(segments):
            return True
        # A room is a place in every form ("rooms", "room1", "roomLabel") but "roomSize".
        if segment in ("room", "rooms") and segments[index + 1 : index + 2] != ["size"]:
            return True
        if segment == "ipv" and segments[index + 1 : index + 2] in (["4"], ["6"]):
            return True
        if segment.endswith(_EDGE_FRAGMENTS):
            return True
    return False


def is_sensitive_path(path):
    """True when a dotted field path, or any field on the way to it, is sensitive."""
    if not isinstance(path, str):
        return False
    return is_sensitive_key(path) or any(map(is_sensitive_key, path.split(".")))


def clean_path(path):
    """A dotted field path for a report, checked segment by segment.

    Field names stay readable however long the whole path is. What is below a sensitive
    field is replaced: a dictionary key there is user data, not a field name.
    """
    kind = _kind(path)  # an address or an e-mail spans the dots
    if kind:
        return f"<redacted:{kind}>"
    segments, below = [], False
    for segment in path.split("."):
        segments.append("<redacted:key>" if below else _clean_key(segment, ()))
        below = below or is_sensitive_key(segment)
    return ".".join(segments)


def has_field_below_sensitive(path):
    """True when a path goes on after a sensitive field."""
    return isinstance(path, str) and any(map(is_sensitive_key, path.split(".")[:-1]))


def _is_ipv6(candidate):
    # Compressed ("::") or full eight-group forms only: times such as 12:30 never match.
    if "::" not in candidate and candidate.count(":") != 7:
        return False
    try:
        ipaddress.IPv6Address(candidate)
    except ValueError:
        return False
    return True


def _has_ip(text):
    if any(all(int(part) <= 255 for part in m.split(".")) for m in _IPV4.findall(text)):
        return True
    return any(_is_ipv6(m) for m in _IPV6.findall(text))


def _has_bare_mac(text):
    """Digit-and-letter runs, or all-uppercase runs; lowercase plain words are left alone."""
    return any(
        (re.search(r"\d", m) and re.search(r"[A-Fa-f]", m)) or m.isupper()
        for m in _BARE_MAC.findall(text)
    )


def is_identifier(word):
    """A single word of a log line that is an address or a long hexadecimal ID."""
    if len(word) > 128:
        return True
    word = word.strip(",;:.()[]'\"")
    return _has_bare_mac(word) or _has_ip(word) or _LONG_HEX.fullmatch(word) is not None


def _kind(text, ip_allowed=True):
    """Name the sensitive shape found anywhere in text, or None."""
    for name, pattern in _PATTERNS[:3]:
        if pattern.search(text) or (name == "mac" and _has_bare_mac(text)):
            return name
    if ip_allowed and _has_ip(text):
        return "ip"
    if _PATTERNS[3][1].search(text):
        return "hex"
    return None


def _clean_key(key, used):
    text = key if isinstance(key, str) else str(key)
    kind = _kind(text)
    if kind is None:
        if len(text) > 32:
            kind = "long"
        elif text.lower() not in KNOWN_FIELDS and not _ENUM_LIKE.match(text):
            kind = "text"
        else:
            return text
    name = f"<redacted:{kind}>"
    candidate, index = name, 0
    while candidate in used:
        index += 1
        candidate = f"{name}-{index}"
    return candidate


def sanitize(value, key=None, depth=0):
    """Return a JSON-serializable copy of value with sensitive data redacted."""
    if is_sensitive_key(key):
        return "<redacted:key>"
    if depth >= MAX_DEPTH:
        return "<redacted:depth>"
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            out[_clean_key(k, out)] = sanitize(v, k, depth + 1)
        return out
    if isinstance(value, (set, frozenset)):
        items = [sanitize(item, None, depth + 1) for item in value]
        try:
            return sorted(items)
        except TypeError:
            return items
    if isinstance(value, (list, tuple)):
        return [sanitize(item, None, depth + 1) for item in value]
    if isinstance(value, (bytes, bytearray)):
        return "<redacted:bytes>"
    if isinstance(value, str):
        exempt = isinstance(key, str) and _VERSION_KEY.search(key) is not None
        kind = _kind(value, ip_allowed=not exempt)
        if kind:
            return f"<redacted:{kind}>"
        if len(value) > 32:
            return "<redacted:long>"
        known = isinstance(key, str) and key.lower() in KNOWN_FIELDS
        if not known and not _ENUM_LIKE.match(value):
            return "<redacted:text>"
        return value
    if isinstance(value, bool) or value is None or isinstance(value, float):
        return value
    if isinstance(value, int):
        return "<redacted:long>" if len(str(abs(value))) > 9 else value
    return "<redacted:type>"


class Pseudonyms:
    """Stable device-N labels derived from a salted HMAC; the salt stays local."""

    def __init__(self, salt, labels=None):
        self._salt = salt
        self._labels = dict(labels or {})

    def _digest(self, raw_key):
        return hmac.new(self._salt, str(raw_key).encode(), hashlib.sha256).hexdigest()

    def label(self, raw_key):
        digest = self._digest(raw_key)
        if digest not in self._labels:
            self._labels[digest] = f"device-{len(self._labels) + 1}"
        return self._labels[digest]

    def export_state(self):
        return {"salt": self._salt.hex(), "labels": dict(self._labels)}

    @classmethod
    def from_state(cls, state):
        return cls(bytes.fromhex(state["salt"]), state.get("labels"))
