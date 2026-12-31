"""What must never leave the computer: the device's own numbers and the person's names. Not a program."""
from __future__ import annotations

import getpass
import os
import re
import socket
from pathlib import Path
from typing import NamedTuple

NUMBER_KEYS = re.compile(r"serial|imei|meid|esn$|mac(addr)?$|macaddress|btaddr|bdaddr|address$|android_id|\.iccid|\.imsi|cid$", re.IGNORECASE)
NAME_KEYS = re.compile(r"^gsm\.(sim\.)?operator\.alpha|^ro\.boot\.(serial|cpuid)", re.IGNORECASE)
EMPTY = re.compile(r"^[0:.\-\s]*$|^unknown$|^null$|^0123456789ABCDEF$", re.IGNORECASE)
PATTERNS: tuple[tuple[str, str], ...] = (
    ("a private key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("a hardware address", r"\b(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b"),
    ("a 15-digit number, like an IMEI", r"(?<![\dA-Fa-fx.])\d{15}(?![\dA-Fa-f.])"),
    ("an e-mail address", r"\b[\w.+-]+@[\w-]+\.[\w.-]*[A-Za-z]\b"),
)
HARMLESS = re.compile(r"^(00:){5}00$|^(ff:){5}ff$|^0{15}$|@users\.noreply\.github\.com$|@example\.|^git@|noreply@", re.IGNORECASE)


class Secret(NamedTuple):
    kind: str
    value: str


def of_the_device(folder: Path) -> list[Secret]:
    """Values from the report's raw answers, which stay on this computer."""
    raw = folder / "1-original" / "report" / "raw"
    try:
        listing = (raw / "getprop.txt").read_text(encoding="utf-8", errors="replace")
    except OSError:
        listing = ""
    found: list[Secret] = []
    for key, value in re.findall(r"^\[([^\]]+)\]: \[(.*)\]\s*$", listing, flags=re.MULTILINE):
        for part in value.split(","):
            if len(part.strip()) >= 5 and not EMPTY.match(part.strip()) and (NUMBER_KEYS.search(key) or NAME_KEYS.search(key)):
                found.append(Secret(f"the device's {key}", part.strip()))
    # A Mac's USB list writes the serial number a second time, as hex.
    return found + [Secret(f"{one.kind}, written as hex", one.value.encode().hex()) for one in found]


def of_the_computer() -> list[Secret]:
    names = [("the home folder", str(Path.home())), ("the computer's name", socket.gethostname().split(".")[0]), ("the user name", _user())]
    return [Secret(kind, value) for kind, value in names if len(value) >= 5 and value.lower() not in ("ubuntu", "admin", "localhost", "/root")]


def _user() -> str:
    try:
        return getpass.getuser()
    except (KeyError, OSError):
        return os.environ.get("USERNAME", "")


def secrets(folder: Path) -> list[Secret]:
    """Longest first, so that a value inside another one doesn't cut it up."""
    unique = dict.fromkeys(of_the_device(folder) + of_the_computer())
    return sorted(unique, key=_length, reverse=True)


def _length(one: Secret) -> int:
    return len(one.value)


def kinds_in(text: str, known: list[Secret], allowed: list[str]) -> list[str]:
    """What kind of private thing the text holds. The value itself is never returned."""
    lower = text.lower()
    found = [one.kind for one in known if one.value.lower() in lower and one.value not in allowed]
    for kind, pattern in PATTERNS:
        if any(not HARMLESS.search(hit) and hit not in allowed for hit in re.findall(pattern, text)):
            found.append(kind)
    return list(dict.fromkeys(found))


def redact(text: str, known: list[Secret]) -> str:
    text = text.replace(str(Path.home()), "~")
    for one in known:
        text = re.sub(re.escape(one.value), "[removed]", text, flags=re.IGNORECASE)
    for _kind, pattern in PATTERNS:
        text = re.sub(pattern, "[removed]", text)
    return text
