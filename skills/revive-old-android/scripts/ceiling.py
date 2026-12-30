#!/usr/bin/env python3
"""Say how new an Android this device can realistically run, and what sets the limit.

Usage:
  python3 scripts/ceiling.py --report DEVICE_FOLDER/1-original/report/summary.json [--json]
  python3 scripts/ceiling.py --kernel 4.9 --ram 3800 --bits 64 [--json]

--kernel is the version of the kernel the new system would run on. That is the device's own kernel at
first, and a sibling's newer one if the research finds it: run it again with that number.

It changes nothing and needs neither device nor network. The answer is an upper limit, not a promise:
driver files, storage and a person who ports it decide the rest. See references/choose/choosing-a-system.md.

Exit code: 0 an answer was printed; 2 wrong arguments or no kernel version known.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import NamedTuple

sys.dont_write_bytecode = True  # no build leftovers in the skill folder
import _shared as shared  # noqa: E402

NEWEST = 17.0
# Newest Android that LineageOS officially reached on each kernel, counted over its 814 device pages on 2026-12-30.
REACHED = {(3, 0): 7.1, (3, 4): 11.0, (3, 10): 11.0, (3, 18): 11.0, (4, 4): 15.0, (4, 9): 15.0}
# Lowest kernel that Android's own network loader accepts, without special work.
FLOORS = ((12.0, (4, 9)), (14.0, (4, 14)), (15.0, (4, 19)), (16.0, (5, 4)))
# Memory in GB that Google named as the least for a new phone with that version.
MEMORY = ((8.1, 0.5), (11.0, 1.0), (13.0, 2.0))
NEEDS_64_BIT = 16.0
VERSIONS = (4.4, 5.1, 6.0, 7.1, 8.1, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0)


class Limit(NamedTuple):
    what: str
    android: float
    why: str


def before(version: float) -> float:
    return max(one for one in VERSIONS if one < version)


def kernel_pair(words: str) -> tuple[int, int] | None:
    match = re.match(r"\s*(\d+)\.(\d+)", words)
    return (int(match.group(1)), int(match.group(2))) if match else None


def said(version: float) -> str:
    return str(int(version)) if version == int(version) else str(version)


def by_kernel(kernel: tuple[int, int]) -> Limit:
    """The nearest known kernel at or below this one."""
    known = [one for one in REACHED if one <= kernel]
    name = f"{kernel[0]}.{kernel[1]}"
    if not known:
        return Limit("kernel", 4.4, f"Kernel {name} is older than any that LineageOS lists.")
    if kernel >= (4, 14):
        return Limit("kernel", NEWEST, "LineageOS runs its newest version on devices with kernel 4.14 and newer.")
    top = REACHED[max(known)]
    return Limit("kernel", top, f"No official LineageOS device with a {max(known)[0]}.{max(known)[1]} kernel got past Android {said(top)}.")


def by_floor(kernel: tuple[int, int]) -> Limit:
    for android, least in FLOORS:
        if kernel < least:
            return Limit("kernel without extra work", before(android), f"Android {said(android)} asks for kernel {least[0]}.{least[1]} or newer; going past that needs backported kernel parts.")
    return Limit("kernel without extra work", NEWEST, "The kernel meets what the newest Android asks for.")


def by_memory(ram_mb: int) -> Limit:
    sold_as = ram_mb * 1.12 / 1024  # the system reports less than the box says
    for android, least in MEMORY:
        if sold_as < least:
            return Limit("memory", before(android), f"{ram_mb} MB of memory; Google named {least:g} GB as the least for Android {said(android)}.")
    return Limit("memory", NEWEST, f"{ram_mb} MB of memory is above every minimum Google published.")


def by_bits(bits: int) -> Limit:
    if bits == 64:
        return Limit("processor", NEWEST, "A 64-bit processor.")
    return Limit("processor", before(NEEDS_64_BIT), f"A 32-bit processor; Android {said(NEEDS_64_BIT)} needs a 64-bit kernel.")


def answer(kernel: tuple[int, int], ram_mb: int, bits: int, now: str) -> dict[str, shared.Json]:
    limits = [by_kernel(kernel), by_bits(bits)] + ([by_memory(ram_mb)] if ram_mb else [])
    top = min(limits, key=_android)
    floor = by_floor(kernel)
    easy = min(top.android, floor.android)
    advice = f"Look for systems up to Android {said(top.android)}, newest first. A version that works fully on a sibling beats a newer one with broken parts."
    if top.what == "kernel" and top.android < NEWEST:
        advice += " A sibling with the same chip and a newer kernel would raise this limit; run this again with its kernel version."
    return {
        "android_now": now,
        "newest_realistic": said(top.android),
        "newest_without_backports": said(easy),
        "limited_by": top.what if top.android < NEWEST else "nothing in the report",
        "limits": [{"what": one.what, "android": said(one.android), "why": one.why} for one in [*limits, floor]],
        "advice": advice,
    }


def _android(limit: Limit) -> float:
    return limit.android


def from_report(path: Path) -> tuple[str, int, int, str]:
    found = json.loads(path.read_text(encoding="utf-8"))
    parts = {name: found.get(name) if isinstance(found.get(name), dict) else {} for name in ("kernel", "memory", "chip", "android")}
    ram, bits = parts["memory"].get("ram_mb"), parts["chip"].get("kernel_bits") or parts["chip"].get("bits")
    return str(parts["kernel"].get("version") or ""), ram if isinstance(ram, int) else 0, 32 if bits == 32 else 64, str(parts["android"].get("version") or "")


def main() -> int:
    parser = argparse.ArgumentParser(description="Say how new an Android this device can realistically run, and what sets the limit.")
    parser.add_argument("--report", metavar="FILE", help="summary.json from read_device.py")
    parser.add_argument("--kernel", metavar="VERSION", help="kernel version, instead of the report's")
    parser.add_argument("--ram", type=int, metavar="MB", help="memory in MB, instead of the report's")
    parser.add_argument("--bits", type=int, choices=(32, 64), help="processor, instead of the report's")
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args()
    known: tuple[str, int, int, str] = ("", 0, 64, "")
    if args.report:
        try:
            known = from_report(Path(args.report))
        except (OSError, ValueError) as problem:
            parser.error(f"can't read the report: {problem}")
    kernel = kernel_pair(args.kernel or known[0])
    if not kernel:
        parser.error("no kernel version: give --report or --kernel")
    result = answer(kernel, args.ram or known[1], args.bits or known[2], known[3])
    if args.json:
        print(json.dumps(result, indent=2))
        return 0
    rows: list[dict[str, shared.Json] | shared.Json] = result["limits"] if isinstance(result["limits"], list) else []
    print(f"Upper limit         Android {result['newest_realistic']} (set by: {result['limited_by']}). Whether a system exists for this model is a separate question.")
    print(f"Without extra work  Android {result['newest_without_backports']}")
    for row in rows:
        if isinstance(row, dict):
            print(f"  {row['what']}: up to Android {row['android']}. {row['why']}")
    print(f"Next  {result['advice']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
