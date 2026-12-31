# Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
# Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
# Commercial use requires the written permission of the author.
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

"""What the cloud answers about the firmware of the purifiers. Nothing is installed."""

import re
from dataclasses import dataclass

ENDPOINT = "/cloud/v2/deviceManaged/getFirmwareUpdateInfoList"
_VERSION = re.compile(r"[\w.+-]{1,64}", re.ASCII)


# Lists of versions in an answer; only the first is read, the others are counted.
_LISTS = ("cidFwInfoList", "macIDFwInfoList", "configModelFwInfoList")


@dataclass(frozen=True)
class Part:
    """One part of a purifier with a firmware of its own: on it, and the newest offered."""

    installed: str
    latest: str
    main: bool = False


@dataclass(frozen=True)
class Firmware:
    """Every part of a purifier, the main one first."""

    parts: tuple[Part, ...]

    @property
    def installed(self) -> str:
        return _as_in_the_app([part.installed for part in self.parts])

    @property
    def latest(self) -> str:
        return _as_in_the_app([part.latest for part in self.parts])


def _as_in_the_app(versions):
    """The main version, and the others in brackets: 1.0.08 (1.0.10)."""
    first, *others = versions
    return f"{first} ({', '.join(others)})" if others else first


def readable(versions) -> bool:
    """Whether every version is a short word: nothing else of the cloud is kept or shown."""
    return all(isinstance(v, str) and _VERSION.fullmatch(v) for v in versions)


def firmware_of(parts) -> Firmware | None:
    """The parts with readable versions, the main one first; None without any."""
    parts = [part for part in parts if readable((part.installed, part.latest))]
    parts.sort(key=lambda part: not part.main)
    return Firmware(tuple(parts)) if parts else None


def _parts_by_cid(items):
    """Every part in the answer, readable or not, by purifier."""
    found = {}
    for item in items:
        if not isinstance(item, dict) or not isinstance(cid := item.get("deviceCid"), str):
            continue
        if not isinstance(updates := item.get("firmUpdateInfos"), list):
            continue
        found.setdefault(cid, []).extend(
            Part(
                update.get("currentVersion"),
                update.get("latestVersion"),
                update.get("isMainFw") is True,
            )
            for update in updates
            if isinstance(update, dict)
        )
    return found


def _result(answer):
    """What an accepted answer holds; None when the cloud refused."""
    if not isinstance(answer, dict) or answer.get("code") != 0:
        return None
    result = answer.get("result")
    return result if isinstance(result, dict) else None


def _items(result):
    """The purifiers of the list that is read; None without the list."""
    items = result.get(_LISTS[0]) if result is not None else None
    return items if isinstance(items, list) else None


def parse_firmware(answer) -> dict[str, Firmware] | None:
    """Versions by cid, only where they are readable; None when the cloud refused.

    Read here and not by pyvesync, which rejects the whole answer for one odd purifier and
    writes its name and the text of the cloud in the log. A purifier can have more than one part
    with a firmware, and an update can be for one that is not the main.
    """
    if (items := _items(_result(answer))) is None:
        return None
    found = {cid: firmware_of(parts) for cid, parts in _parts_by_cid(items).items()}
    return {cid: firmware for cid, firmware in found.items() if firmware}


def describe_answer(answer) -> dict[str, int | None] | None:
    """How much is in an accepted answer, for the diagnostics: numbers, no text of the cloud.

    Also when the list that is read is missing: the numbers then say where the rest is.
    """
    if (result := _result(answer)) is None:
        return None
    sizes = {n: len(v) if isinstance(v := result.get(n), list) else None for n in _LISTS}
    parts = [part for found in _parts_by_cid(_items(result) or []).values() for part in found]
    good = sum(readable((part.installed, part.latest)) for part in parts)
    return sizes | {"parts": len(parts), "readable_parts": good}
