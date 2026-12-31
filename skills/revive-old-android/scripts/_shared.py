"""Shared by the scripts next to it: where the revival folder is, where adb is, how commands are run."""
from __future__ import annotations

import os
import platform
import re
import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple, Union

if sys.version_info < (3, 9):  # noqa: UP036
    raise SystemExit(f"These scripts need Python 3.9 or newer. This is Python {platform.python_version()}.")

BASE_NAME = "android-revival"
BASE_ENV = "ANDROID_REVIVAL_BASE"
SYNC_STARTS = ("onedrive", "dropbox", "google drive", "googledrive", "icloud", "nextcloud", "pcloud", "megasync", "box sync")
SYNC_NAMES = ("mobile documents", "cloudstorage")
READY = ("device", "recovery")

Json = Union[str, int, float, bool, None, list["Json"], dict[str, "Json"]]


class Done(NamedTuple):
    code: int | None  # None: the program is missing or gave no answer in time
    out: str
    err: str


class Base(NamedTuple):
    path: Path
    why: str


class Tool(NamedTuple):
    path: str  # "" when missing
    source: str


class Device(NamedTuple):
    serial: str
    state: str
    details: dict[str, str]


def system_name() -> str:
    name = platform.system().lower()
    return {"darwin": "macos"}.get(name, name)


def text(raw: bytes) -> str:
    """Old Android ends its lines with CR LF, sometimes CR CR LF."""
    return raw.decode("utf-8", errors="replace").replace("\r\r\n", "\n").replace("\r\n", "\n")


def run(command: Sequence[str], limit: float = 20.0) -> Done:
    try:
        done = subprocess.run(list(command), check=False, capture_output=True, timeout=limit, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired as late:
        return Done(None, text(late.stdout or b""), f"no answer within {limit:.0f} s")
    except OSError as problem:
        return Done(None, "", str(problem))
    return Done(done.returncode, text(done.stdout), text(done.stderr))


def windows_desktop() -> Path | None:
    if sys.platform != "win32":
        return None
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as key:
            value, _kind = winreg.QueryValueEx(key, "Desktop")
    except OSError:
        return None
    return Path(os.path.expandvars(str(value)))


def linux_desktop() -> Path | None:
    answer = run(["xdg-user-dir", "DESKTOP"], limit=5).out.strip()
    return Path(answer) if answer and Path(answer) != Path.home() else None


def desktop_folder() -> Path:
    name = system_name()
    found = windows_desktop() if name == "windows" else linux_desktop() if name == "linux" else None
    return found or Path.home() / "Desktop"


def synced_by(folder: Path) -> str:
    """The cloud service that uploads this folder, or "" when none is seen."""
    home = Path.home()
    try:
        real = folder.resolve()
    except OSError:
        real = folder
    for part in real.parts:
        low = part.lower()
        if low.startswith(SYNC_STARTS) or low in SYNC_NAMES:
            return part
    for name in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial"):
        root = os.environ.get(name, "")
        if root and Path(root) in (real, *real.parents):
            return "OneDrive"
    if system_name() == "macos" and (home / "Library/Mobile Documents/com~apple~CloudDocs/Desktop").exists() and real == (home / "Desktop").resolve():
        return "iCloud Drive (Desktop & Documents)"
    return ""


def revival_base(explicit: str | None) -> Base:
    """Where device folders go: the desktop, unless it uploads itself somewhere."""
    if explicit:
        return Base(Path(explicit).expanduser(), "given with --base")
    if os.environ.get(BASE_ENV):
        return Base(Path(os.environ[BASE_ENV]).expanduser(), f"set in {BASE_ENV}")
    desktop = desktop_folder()
    if not desktop.is_dir():
        return Base(Path.home() / BASE_NAME, "this computer has no desktop folder, so it is in the home folder")
    service = synced_by(desktop)
    if service:
        return Base(Path.home() / BASE_NAME, f"the desktop is synced by {service}, so it is in the home folder and stays on this computer")
    return Base(desktop / BASE_NAME, "on the desktop")


def program(name: str) -> str:
    return name + ".exe" if system_name() == "windows" else name


def sdk_folders() -> list[Path]:
    home = Path.home()
    found = [Path(os.environ[key]) for key in ("ANDROID_HOME", "ANDROID_SDK_ROOT") if os.environ.get(key)]
    found += [home / "Library/Android/sdk", home / "Android/Sdk"]
    if os.environ.get("LOCALAPPDATA"):
        found.append(Path(os.environ["LOCALAPPDATA"]) / "Android/Sdk")
    return found


def find_tool(name: str, explicit: str | None, base: Path) -> Tool:
    """adb or fastboot: the given path, PATH, the revival tools folder, then an Android SDK."""
    if explicit:
        beside = Path(explicit).expanduser().parent / program(name)
        chosen = Path(explicit).expanduser() if name == "adb" else beside
        return Tool(str(chosen), "given with --adb") if chosen.is_file() else Tool("", "")
    on_path = shutil.which(name)
    if on_path:
        return Tool(on_path, "found in PATH")
    ours = base / "tools" / "platform-tools" / program(name)
    if ours.is_file():
        return Tool(str(ours), "the revival tools folder")
    for folder in sdk_folders():
        there = folder / "platform-tools" / program(name)
        if there.is_file():
            return Tool(str(there), "an Android SDK folder")
    return Tool("", "")


def tool_version(path: str) -> str:
    """adb prints "Version 37.0.3-…" on its second line, fastboot "fastboot version 37.0.3-…" on its first."""
    word = "--version" if "fastboot" in Path(path).stem else "version"
    lines = run([path, word], limit=10).out.splitlines()
    for line in lines:
        if line.startswith("Version "):
            return line.split(None, 1)[1].strip()
    for line in lines:
        if " version " in line:
            return line.split(" version ", 1)[1].strip()
    return ""


def parse_devices(listing: str) -> list[Device]:
    """The lines of `adb devices -l`: serial, state, then key:value words."""
    found: list[Device] = []
    for line in listing.splitlines():
        words = line.split()
        if len(words) < 2 or line.startswith(("*", "List of", "adb server")):
            continue
        rest = line.split(None, 1)[1]
        state = "no permissions" if rest.startswith("no permissions") else words[1]
        details = dict(word.split(":", 1) for word in words[2:] if ":" in word and not word.startswith(("[", "(")))
        found.append(Device(words[0], state, details))
    return found


def adb_devices(adb: str) -> tuple[list[Device], str]:
    answer = run([adb, "devices", "-l"], limit=30)
    if answer.code is None:
        return [], answer.err
    return parse_devices(answer.out), ""


def short(serial: str) -> str:
    """Enough of a serial number to tell two devices apart. The whole one stays off the screen and out of chats."""
    return "..." + serial[-3:] if len(serial) > 6 else serial


def full_name(maker: str, model: str) -> str:
    """Many makers write their name into the model too: "Lenovo K50a40"."""
    return model if maker and model.lower().startswith(maker.lower()) else f"{maker} {model}".strip()


def emmc_names(listing: str) -> dict[str, str]:
    """Area name to device file, from /proc/emmc. MediaTek writes `emmc_p7: START COUNT "boot"`, HTC `mmcblk0p7: SIZE ERASE "boot"`."""
    found = re.findall(r'^(?:emmc_|mmcblk0)p(\d+):\s+[0-9a-fA-F]+\s+[0-9a-fA-F]+\s+"([^"]+)"', listing, flags=re.MULTILINE)
    return {name: f"/dev/block/mmcblk0p{number}" for number, name in found}


def choose_device(adb: str, serial: str | None) -> tuple[str, str]:
    """The serial to work with, or "" and the reason there is none. Its last characters, as doctor.py shows them, are enough."""
    devices, problem = adb_devices(adb)
    if problem:
        return "", f"adb gave no answer: {problem}"
    if serial:
        match = [device for device in devices if device.serial == serial] or [device for device in devices if serial.strip(".") and device.serial.endswith(serial.strip("."))]
        if len(match) != 1:
            return "", f"adb lists {len(match) or 'no'} devices with the serial {short(serial)}. Run doctor.py."
        chosen = match[0]
    elif len(devices) == 1:
        chosen = devices[0]
    else:
        return "", ("No device is listed by adb. Run doctor.py." if not devices else "More than one device is listed. Name one with --serial.")
    if chosen.state not in READY:
        return "", f"The device is listed as '{chosen.state}', not ready. Run doctor.py for the next step."
    return chosen.serial, ""


def shell(adb: str, serial: str, command: str, limit: float = 20.0) -> str:
    """One command on the device. Old Android reports success for everything, so only the text counts."""
    return run([adb, "-s", serial, "shell", command], limit=limit).out


def missing(answer: str) -> bool:
    """True when the device answered that the thing isn't there or may not be read."""
    first = answer.strip().splitlines()[0].lower() if answer.strip() else ""
    words = ("not found", "no such file", "permission denied", "can't find", "inaccessible", "not permitted", "can't open", "cannot open")
    return not first or any(word in first for word in words)
