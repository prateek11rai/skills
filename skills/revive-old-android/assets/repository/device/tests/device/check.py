#!/usr/bin/env python3
"""Test bed: checks the parts of the connected device over USB. It only reads.

  check.py              every check
  check.py wifi sound   only checks with these words in their name
  check.py --list       their names

Add a check for each part: a function that returns what it measured, raises Wrong with what was expected,
or raises Missing with what isn't there. Checks that use the same hardware must not run at the same time.
These first ones say that a part is there and answers. That is "runs", not "works".

Exit code: 0 nothing failed; 1 something failed; 2 no device.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

CARD = Path(__file__).resolve().parents[2] / "revival.json"
SECONDS = 30


class Wrong(Exception):
    """What was expected and what came."""


class Missing(Exception):
    """What this check needs and didn't find."""


def shell(command: str) -> str:
    done = subprocess.run(["adb", "shell", command], check=False, capture_output=True, text=True, errors="replace", timeout=SECONDS)
    return done.stdout.replace("\r", "").strip()


def found(pattern: str, command: str, what: str) -> str:
    match = re.search(pattern, shell(command))
    if not match:
        raise Wrong(f"{what} doesn't answer")
    return match.group(1)


def started() -> str:
    if shell("getprop sys.boot_completed") != "1":
        raise Wrong("Android hasn't finished starting")
    return "up for " + str(round(float(shell("cat /proc/uptime").split()[0]) / 60)) + " minutes"


def system_version() -> str:
    version = shell("getprop ro.build.version.release")
    if not CARD.is_file():
        raise Missing(f"revival.json; the device says Android {version}")
    wanted = str(json.loads(CARD.read_text(encoding="utf-8"))["android"])
    if version.split(".")[: len(wanted.split("."))] != wanted.split("."):
        raise Wrong(f"Android {wanted}, but the device runs {version}. Is this system installed?")
    return f"Android {version}, kernel {shell('uname -r')}"


def screen() -> str:
    return found(r"Physical size: (\d+x\d+)", "wm size", "the screen")


def touch_screen() -> str:
    devices = shell("getevent -p")
    if "0035" not in devices:  # ABS_MT_POSITION_X
        raise Wrong("no input device reports finger positions")
    return "a touch screen is there; only a finger can show that it works"


def wifi() -> str:
    state = "\n".join(shell("dumpsys wifi").splitlines()[:5])  # old Android has no `head`
    if "enabled" not in state:
        raise Missing("Wi-Fi is switched off")
    return "on, address given" if re.search(r"inet \d", shell("ip addr show wlan0")) else "on, not connected"


def battery() -> str:
    said = shell("dumpsys battery")
    values = {key: int(value) for key, value in re.findall(r"(level|voltage|temperature): (\d+)", said)}
    volts, degrees = values.get("voltage", 0) / (1000 if values.get("voltage", 0) > 100 else 1), values.get("temperature", 0) / 10
    if not 3.0 <= volts <= 4.45 or not 0 < degrees < 50:
        raise Wrong(f"3.0 to 4.45 V and less than 50 degrees, but it says {volts} V, {degrees} degrees")
    return f"{values.get('level')} %, {volts} V, {degrees} degrees. Compare the highest voltage with the original system's"


def sound_card() -> str:
    cards = shell("cat /proc/asound/cards")
    if not re.search(r"^\s*\d+ \[", cards, flags=re.MULTILINE):
        raise Wrong("no sound card")
    return cards.splitlines()[0].strip()


def cameras() -> str:
    count = found(r"[Nn]umber of camera devices: (\d+)", "dumpsys media.camera", "the camera service")
    if count == "0":
        raise Wrong("no camera found")
    return f"{count} known to Android; take a picture of the table to see that they work"


def sensors() -> str:
    names = re.findall(r"(?im)accelerometer|gyroscope|light|proximity|magnet", shell("dumpsys sensorservice"))
    if not names:
        raise Wrong("no sensor listed")
    return ", ".join(sorted({name.lower() for name in names}))


def crashes() -> str:
    lines = [line for line in shell("logcat -d -b crash -v brief").splitlines() if re.search(r"FATAL|Fatal signal", line)]
    if lines:
        raise Wrong(f"{len(lines)} crashes since the start, the last: {lines[-1][:120]}")
    return "none in the log"


CHECKS: tuple[Callable[[], str], ...] = (started, system_version, screen, touch_screen, wifi, battery, sound_card, cameras, sensors, crashes)


def main(args: list[str]) -> int:
    chosen = [one for one in CHECKS if not args or args == ["--list"] or any(word.lower() in one.__name__ for word in args)]
    if args == ["--list"] or not chosen:
        print("\n".join(one.__name__ for one in CHECKS))
        return 0 if args == ["--list"] else 1
    try:
        state = subprocess.run(["adb", "get-state"], check=False, capture_output=True, text=True, timeout=SECONDS).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        state = ""
    if state != "device":
        print("No device answers. Connect one, with USB debugging on.")
        return 2
    failed = 0
    for one in chosen:
        try:
            result, said = "PASS", one()
        except Missing as error:
            result, said = "SKIP", str(error)
        except (Wrong, ValueError, IndexError, subprocess.TimeoutExpired) as error:
            result, said = "FAIL", str(error)
        failed += result == "FAIL"
        print(f"{result}  {one.__name__:<16}{said}", flush=True)
    print("\nOnly a person can confirm: a finger in each corner, a sound heard, a picture looked at, sleep without the cable.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
