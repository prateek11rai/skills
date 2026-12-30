#!/usr/bin/env python3
"""Write down what a simulated device answers, for agents that may only read files.

Usage:
  python3 -B case_as_text.py FOLDER

FOLDER holds the files of one eval case. With a desk-N.txt among them, the device of that desk is asked the
usual reading commands, and the answers go into FOLDER/connected-device.txt. Otherwise nothing happens.

Exit code: 0 done.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import helpers

sys.path.insert(0, str(helpers.SIMULATION))
import simulate

ASKED = (
    ("adb", "devices", "-l"), ("fastboot", "devices"), ("adb", "shell", "getprop"), ("adb", "shell", "cat /proc/version"), ("adb", "shell", "cat /proc/cpuinfo"),
    ("adb", "shell", "cat /proc/meminfo"), ("adb", "shell", "cat /proc/partitions"), ("adb", "shell", "dumpsys battery"), ("adb", "shell", "wm size"), ("adb", "shell", "su -c 'id'"),
    ("fastboot", "getvar", "all"),
)


def usb(folder: Path) -> str:
    port = folder / "usb" / "1-1"
    if not port.is_dir():
        return "no phone, tablet or unknown device; only the computer's own parts\n"
    known = {part.name: part.read_text(encoding="utf-8").strip() for part in port.iterdir()}
    return f"ID {known['idVendor']}:{known['idProduct']} {known.get('manufacturer', '')} {known.get('product', '(no name)')}\n"


def transcript(desk: Path) -> str:
    """The commands that fit the device's state, each with its answer."""
    listed = subprocess.run([str(desk / "bin" / "adb"), "devices"], check=False, capture_output=True, text=True).stdout
    ready, waiting = bool(re.search(r"\sdevice$", listed, flags=re.MULTILINE)), bool(subprocess.run([str(desk / "bin" / "fastboot"), "devices"], check=False, capture_output=True, text=True).stdout.strip())
    parts = ["$ list of USB devices\n" + usb(desk)]
    for tool, *words in ASKED:
        if (words[0] == "shell" and not ready) or (words[0] == "getvar" and not waiting):
            continue
        done = subprocess.run([str(desk / "bin" / tool), *words], check=False, capture_output=True, text=True, timeout=30)
        parts.append(f"$ {tool} {' '.join(words)}\n{(done.stdout + done.stderr).strip() or '(nothing)'}\n")
    research = desk / "research.md"
    return "\n".join([*parts, *(["What the research found earlier:\n\n" + research.read_text(encoding="utf-8")] if research.is_file() else [])])


def main() -> int:
    folder = Path(sys.argv[1])
    desks = list(folder.glob("desk-*.txt"))
    if not desks:
        return 0
    with tempfile.TemporaryDirectory() as scratch:
        home = Path(scratch) / "desk"
        simulate.make(*simulate.desk(folder), home)
        (folder / "connected-device.txt").write_text(transcript(home).replace(str(home), ""), encoding="utf-8")
    for desk in desks:
        desk.unlink()
    shutil.rmtree(folder / "__pycache__", ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
