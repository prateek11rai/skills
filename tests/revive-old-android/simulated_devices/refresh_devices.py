#!/usr/bin/env python3
"""Refresh the device sheet of the revive-old-android evals from LineageOS's public device pages.

Usage:
  git clone --depth 1 https://github.com/LineageOS/lineage_wiki.git FOLDER
  uv run tests/revive-old-android/simulated_devices/refresh_devices.py FOLDER            # check the ceiling rules against every device
  uv run tests/revive-old-android/simulated_devices/refresh_devices.py FOLDER --write    # and write the sheet again

The check compares scripts/ceiling.py with what LineageOS officially reached on each device: the rule
may promise more than was done, never less, for phones and tablets. The sheet takes a spread of makers, chips and kernels.

Exit code: 0 the rules hold; 1 a device got further than the rules say; 2 wrong arguments.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import NamedTuple

import yaml

ROOT = Path(__file__).resolve().parents[3]
SKILL = ROOT / "skills" / "revive-old-android"
SHEET = SKILL / "evals" / "environment" / "simulation" / "devices.json"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SKILL / "scripts"))
import ceiling

ANDROID = {"13.0": 6.0, "14.1": 7.1, "15.1": 8.1, "16.0": 9.0, "17.1": 10.0, "18.1": 11.0, "19.1": 12.0, "20.0": 13.0, "20": 13.0, "21.0": 14.0, "21": 14.0, "22.1": 15.0, "22.2": 15.0, "23.0": 16.0, "23.2": 16.0, "24.0": 17.0}
FROM = {
    "Samsung": "South Korea", "LG": "South Korea", "Sony": "Japan", "HTC": "Taiwan", "ASUS": "Taiwan", "Google": "United States", "Motorola": "United States",
    "Amazon": "United States", "NVIDIA": "United States", "Essential": "United States", "Razer": "Singapore", "Nextbit": "United States", "Nokia": "Finland",
    "Fairphone": "Netherlands", "BQ": "Spain", "Wileyfox": "United Kingdom", "SHIFT": "Germany", "F(x)tec": "United Kingdom", "YU": "India", "10.or": "India",
    "Yandex": "Russia", "Vsmart": "Vietnam",
}
HANDHELD = ("phone", "tablet", "foldable")
MOST_OF_ONE_MAKER = {"Samsung": 9, "Xiaomi": 6, "Motorola": 6, "LG": 4, "Google": 6, "OnePlus": 3, "Sony": 5, "ASUS": 3, "Amazon": 3, "Lenovo": 3, "Huawei": 3, "HTC": 3, "Nokia": 2}


class Page(NamedTuple):
    code: str
    maker: str
    name: str
    models: list[str]
    kind: str
    chip: str
    kernel: str
    bits: int
    ram_mb: int
    released: str
    reached: float
    built_now: bool


def memory_mb(words: str) -> int:
    """The smallest size on offer, as the system would report it."""
    sizes = [float(number) * (1024 if unit.upper() == "GB" else 1) for number, unit in re.findall(r"([\d.]+)\s*(GB|MB)", words, flags=re.IGNORECASE)]
    listed = re.match(r"\s*([\d.]+)(?:/[\d.]+)+\s*GB", words)
    return int((float(listed.group(1)) * 1024 if listed else min(sizes, default=0.0)) * 0.93)


def page(path: Path) -> Page | None:
    found = yaml.safe_load(path.read_text(encoding="utf-8"))
    kernel, versions = found.get("kernel"), found.get("versions") or []
    reached = max((ANDROID.get(str(one), 0.0) for one in versions), default=0.0)
    if not isinstance(kernel, dict) or not reached:
        return None
    chip, name = found.get("soc"), found.get("name")
    models = found.get("models") or []
    return Page(
        str(found["codename"]), str(found["vendor"]), str(name[0] if isinstance(name, list) else name), [str(one) for one in models][:3], str(found.get("type", "")),
        str(chip[0] if isinstance(chip, list) else chip), str(kernel["version"]), 64 if "64" in str(found.get("architecture")) else 32, memory_mb(str(found.get("ram", ""))),
        str(found.get("release", ""))[:4], reached, bool(found.get("maintainers")),
    )


def order(one: Page) -> tuple[str, str, str]:
    return one.maker, one.kernel, one.code


def spread(pages: list[Page]) -> list[Page]:
    """For each maker the devices that differ most: a new kernel or chip maker each time, oldest first."""
    chosen: list[Page] = []
    for maker in sorted({one.maker for one in pages}):
        seen: set[tuple[str, str]] = set()
        own = [one for one in sorted(pages, key=order) if one.maker == maker and one.kind.split()[0] in HANDHELD]
        for one in own:
            mark = (one.kernel, one.chip.split()[0] + one.kind)
            if mark not in seen and sum(two.maker == maker for two in chosen) < MOST_OF_ONE_MAKER.get(maker, 1):
                seen.add(mark)
                chosen.append(one)
    return chosen


def main() -> int:
    parser = argparse.ArgumentParser(description="Refresh the device sheet of the revive-old-android evals.")
    parser.add_argument("wiki", metavar="FOLDER", help="a clone of LineageOS/lineage_wiki")
    parser.add_argument("--write", action="store_true", help="write the sheet")
    args = parser.parse_args()
    folder = Path(args.wiki) / "_data" / "devices"
    if not folder.is_dir():
        parser.error(f"{folder} isn't there")
    pages = [one for one in (page(path) for path in sorted(folder.glob("*.yml"))) if one]
    wrong = 0
    for one in pages:
        kernel = ceiling.kernel_pair(one.kernel)
        limit = float(str(ceiling.answer(kernel, one.ram_mb, one.bits, "")["newest_realistic"])) if kernel else 0.0
        if limit < one.reached:
            counts = one.kind.split()[0] in HANDHELD  # TV boxes and boards are not what the skill is for
            wrong += counts
            print(f"{'RULE TOO LOW' if counts else 'not a phone or tablet'}  {one.maker} {one.name} ({one.code}): kernel {one.kernel}, {one.ram_mb} MB, {one.bits} bit: rule says {limit}, reached {one.reached}")
    print(f"{len(pages)} devices checked, {wrong} phones or tablets got further than the rules say")
    if args.write:
        kept = json.loads(SHEET.read_text(encoding="utf-8"))["made_up"] if SHEET.is_file() else []
        real = [{**one._asdict(), "maker_from": FROM.get(one.maker, "China")} for one in spread(pages)]
        sheet = {
            "about": "Devices for the simulated runs. 'real' comes from LineageOS's public device pages (kernel and versions are LineageOS's). 'made_up' stands for common kinds of regional and no-name devices; no such model exists.",
            "source": "https://github.com/LineageOS/lineage_wiki",
            "real": real, "made_up": kept,
        }
        SHEET.write_text(json.dumps(sheet, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"{len(real)} real and {len(kept)} made-up devices written to {SHEET.relative_to(ROOT)}")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
