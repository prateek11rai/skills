#!/usr/bin/env python3
"""Read what an Android device says about itself, without changing it.

Usage:
  python3 scripts/read_device.py --out FOLDER [--serial SERIAL] [--adb PATH] [--base FOLDER] [--json]

Runs a fixed list of read commands through `adb shell`: properties, /proc and /sys files, the
storage layout, the battery, the screen size, the lists of features and packages. It installs
nothing, taps nothing, writes nothing on the device and never runs `su`.

Writes into FOLDER:
  raw/NAME.txt    every answer as it came. PRIVATE: holds the serial number and maybe more.
  summary.json    the findings, without serial numbers, addresses or the names of the person's apps.
  summary.md      the same for reading, with what each finding means for the work.

Old Android reports success for every command, so only the text of an answer counts here.

Exit code: 0 the report is written; 1 the device stopped answering; 2 wrong arguments;
3 no device is ready (run doctor.py).
"""
from __future__ import annotations

import argparse
import gzip
import json
import re
import sys
import time
from pathlib import Path
from typing import NamedTuple

sys.dont_write_bytecode = True  # no build leftovers in the skill folder
import _shared as shared  # noqa: E402

BY_NAME = "ls -l /dev/block/platform/*/by-name /dev/block/platform/*/*/by-name /dev/block/by-name /dev/block/bootdevice/by-name 2>/dev/null"
SU_PLACES = "ls -l /system/bin/su /system/xbin/su /sbin/su /su/bin/su /system/sbin/su /debug_ramdisk/su /sbin/.magisk 2>/dev/null"
READS: tuple[tuple[str, str], ...] = (
    ("getprop", "getprop"),
    ("cpuinfo", "cat /proc/cpuinfo"),
    ("cores", "cat /sys/devices/system/cpu/possible"),
    ("version", "cat /proc/version"),
    ("machine", "uname -m"),
    ("meminfo", "cat /proc/meminfo"),
    ("partitions", "cat /proc/partitions"),
    ("mounts", "cat /proc/mounts"),
    ("dumchar", "cat /proc/dumchar_info"),
    ("mtd", "cat /proc/mtd"),
    ("emmc", "cat /proc/emmc"),
    ("by-name", BY_NAME),
    ("block-sizes", 'for b in /sys/block/*; do echo "$b $(cat $b/size)"; done'),
    ("df", "df"),
    ("fstab", "cat /fstab.* /vendor/etc/fstab.* /system/vendor/etc/fstab.* /system/etc/fstab.* /etc/recovery.fstab 2>/dev/null"),
    ("id", "id"),
    ("su", SU_PLACES),
    ("getenforce", "getenforce"),
    ("modules", "cat /proc/modules"),
    ("input", "cat /proc/bus/input/devices"),
    ("i2c", 'for d in /sys/bus/i2c/devices/*; do echo "$d $(cat $d/name 2>/dev/null)"; done'),
    ("platform-devices", "ls /sys/bus/platform/devices"),
    ("platform-drivers", "ls /sys/bus/platform/drivers"),
    ("hal", "ls /system/lib/hw /vendor/lib/hw /system/lib64/hw /vendor/lib64/hw 2>/dev/null"),
    ("firmware", "ls /system/etc/firmware /vendor/firmware /system/vendor/firmware /etc/firmware 2>/dev/null"),
    ("kernel-modules", "ls /system/lib/modules /vendor/lib/modules 2>/dev/null"),
    ("power", 'for f in /sys/class/power_supply/*/uevent; do echo "== $f"; cat $f; done'),
    ("battery", "dumpsys battery"),
    ("wm-size", "wm size"),
    ("wm-density", "wm density"),
    ("features", "pm list features"),
    ("system-packages", "pm list packages -s -f"),
    ("user-packages", "pm list packages -3"),
    ("sensors", "dumpsys sensorservice"),
    ("config", "ls -l /proc/config.gz"),
)
SLOW = ("battery", "features", "system-packages", "user-packages", "sensors")
# First match wins. Each pattern is tried against the chip names the device reports, lower case.
FAMILIES: tuple[tuple[str, str], ...] = (
    ("MediaTek", r"^mt\d{4}|mediatek"),
    ("Qualcomm", r"qcom|qualcomm|^msm\d|^apq\d|^sdm\d|^sm\d{4}|^sda\d|snapdragon"),
    ("Samsung Exynos", r"exynos|^universal\d|^smdk|^s5e\d|^s5p"),
    ("Unisoc (Spreadtrum)", r"^sc\d{4}|^sp\d{4}|^ums\d|sprd|unisoc|spreadtrum"),
    ("Allwinner", r"^sun\d+i|allwinner|exdroid"),
    ("Rockchip", r"^rk\d{2,4}|rockchip"),
    ("HiSilicon Kirin", r"^hi\d{4}|kirin|hisilicon"),
    ("Intel", r"intel|clovertrail|baytrail|moorefield|cherrytrail|sofia|merrifield"),
    ("Amlogic", r"amlogic|^meson|^gx[bl]"),
    ("Nvidia Tegra", r"tegra|nvidia"),
    ("Broadcom", r"^bcm\d|broadcom"),
    ("Marvell", r"^pxa\d|marvell"),
    ("Texas Instruments OMAP", r"^omap\d"),
)
CHARGE = {"1": "unknown", "2": "charging", "3": "discharging", "4": "not charging", "5": "full"}
HEALTH = {"1": "unknown", "2": "good", "3": "too hot", "4": "dead", "5": "voltage too high", "6": "failure", "7": "too cold"}
FEATURES = {
    "mobile network": "android.hardware.telephony",
    "back camera": "android.hardware.camera",
    "front camera": "android.hardware.camera.front",
    "Bluetooth": "android.hardware.bluetooth",
    "Wi-Fi": "android.hardware.wifi",
    "NFC": "android.hardware.nfc",
    "GPS": "android.hardware.location.gps",
    "USB host (OTG)": "android.hardware.usb.host",
    "low-memory device": "android.hardware.ram.low",
}
LEAST_STORAGE = 200 * 1000 * 1000  # bytes; less than this is a wrong answer, not a small device
USER_DATA = ("userdata", "usrdata", "data", "cache", "fat", "media", "sdcard")


class Area(NamedTuple):
    name: str
    node: str
    size_mb: float


class Note(NamedTuple):
    finding: str
    meaning: str


def read_all(adb: str, serial: str, raw: Path) -> dict[str, str]:
    """Every answer, kept as it came. A read that gives no answer is an empty text, not a stop."""
    answers: dict[str, str] = {}
    for name, command in READS:
        answers[name] = shared.shell(adb, serial, command, limit=60 if name in SLOW else 20)
    if shared.missing(answers["wm-size"]):
        answers["window"] = shared.shell(adb, serial, "dumpsys window", limit=60)  # Android 4.2 has no wm
    for name, answer in answers.items():
        (raw / f"{name}.txt").write_text(answer, encoding="utf-8")
    return answers


def save_kernel_config(adb: str, serial: str, raw: Path, listing: str) -> bool:
    if shared.missing(listing):
        return False
    packed = raw / "config.gz"
    shared.run([adb, "-s", serial, "pull", "/proc/config.gz", str(packed)], limit=60)
    try:
        (raw / "kernel-config.txt").write_bytes(gzip.decompress(packed.read_bytes()))
    except (OSError, EOFError, gzip.BadGzipFile):
        return False
    return True


def properties(listing: str) -> dict[str, str]:
    return dict(re.findall(r"^\[([^\]]+)\]: \[(.*)\]\s*$", listing, flags=re.MULTILINE))


def field(answer: str, name: str) -> str:
    """The value of the first "name : value" or "name=value" line."""
    match = re.search(rf"^\s*{re.escape(name)}\s*[:=]\s*(.*)$", answer, flags=re.MULTILINE)
    return match.group(1).strip() if match else ""


def number(words: str) -> int:
    match = re.search(r"-?\d+", words)
    return int(match.group()) if match else 0


def listed(answer: str) -> list[str]:
    """The entries of one or more `ls` answers, without folder headings and error lines."""
    lines = [line.strip() for line in answer.splitlines()]
    return sorted({line for line in lines if line and not line.endswith(":") and " " not in line and "No such file" not in line})


def chip_family(names: list[str]) -> tuple[str, str]:
    for name in names:
        for family, pattern in FAMILIES:
            if re.search(pattern, name.lower()):
                return family, name
    return "not recognised", ", ".join(dict.fromkeys(names)) or "the device names no chip"


def block_sizes(partitions: str) -> dict[str, int]:
    """Device name to size in bytes. /proc/partitions counts in units of 1024 bytes."""
    found = re.findall(r"^\s*\d+\s+\d+\s+(\d+)\s+(\S+)\s*$", partitions, flags=re.MULTILINE)
    return {name: int(blocks) * 1024 for blocks, name in found}


def areas_by_name(listing: str, sizes: dict[str, int]) -> list[Area]:
    found = re.findall(r"(\S+) -> (/dev/block/\S+)\s*$", listing, flags=re.MULTILINE)
    unique = dict(found)
    return [Area(name, node, round(sizes.get(node.rsplit("/", 1)[1], 0) / 1e6, 1)) for name, node in sorted(unique.items())]


def areas_by_dumchar(listing: str) -> list[Area]:
    """Old MediaTek: name, size, start address, type, and the device the area lives on."""
    found = re.findall(r"^(\S+)\s+0x([0-9a-fA-F]+)\s+0x([0-9a-fA-F]+)\s+\d+\s+(\S+)\s*$", listing, flags=re.MULTILINE)
    return [Area(name, f"{node} at 0x{start.lstrip('0') or '0'}", round(int(size, 16) / 1e6, 1)) for name, size, start, node in found]


def cores(possible: str, cpuinfo: str) -> int:
    """The kernel's own list, like 0-7. /proc/cpuinfo leaves out the cores that are asleep."""
    if re.fullmatch(r"\d+(-\d+)?(,\d+(-\d+)?)*", possible.strip()):
        spans = [[int(end) for end in span.split("-")] for span in possible.strip().split(",")]
        return sum(span[-1] - span[0] + 1 for span in spans)
    return len(re.findall(r"^processor\s*:", cpuinfo, flags=re.MULTILINE))


def main_disk(sizes: dict[str, int]) -> str:
    disks = {name: size for name, size in sizes.items() if re.fullmatch(r"mmcblk\d+|sd[a-z]|nand[a-z]?", name)}
    return "mmcblk0" if "mmcblk0" in disks else sorted(disks, key=disks.__getitem__)[-1] if disks else ""


def lock_state(props: dict[str, str]) -> tuple[str, dict[str, shared.Json]]:
    keys = ("ro.boot.verifiedbootstate", "ro.boot.flash.locked", "ro.boot.vbmeta.device_state", "ro.boot.veritymode", "ro.boot.warranty_bit", "ro.oem_unlock_supported", "sys.oem_unlock_allowed")
    said: dict[str, shared.Json] = {key: props[key] for key in keys if props.get(key)}
    state = "not stated by this Android"
    if props.get("ro.boot.flash.locked") == "1" or props.get("ro.boot.vbmeta.device_state") == "locked" or props.get("ro.boot.verifiedbootstate") in ("green", "yellow", "red"):
        state = "locked"
    if props.get("ro.boot.flash.locked") == "0" or props.get("ro.boot.vbmeta.device_state") == "unlocked" or props.get("ro.boot.verifiedbootstate") == "orange":
        state = "unlocked"
    return state, said


def screen(answers: dict[str, str]) -> tuple[str, str]:
    """Size and density, from `wm` or, on Android 4.2, from the window manager's own report."""
    old = re.search(r"init=(\d+x\d+) (\d+)dpi", answers.get("window", ""))
    size = field(answers["wm-size"], "Physical size") or (old.group(1) if old else "")
    return size, field(answers["wm-density"], "Physical density") or (old.group(2) if old else "")


def i2c_names(answer: str) -> list[str]:
    """Lines are "/sys/bus/i2c/devices/0-004c name"; the buses themselves (i2c-0) are left out."""
    pairs = [line.split(None, 1) for line in answer.splitlines()]
    return sorted({pair[1].strip() for pair in pairs if len(pair) == 2 and "/i2c-" not in pair[0] and pair[0].startswith("/sys/")})


def sensor_names(answer: str) -> list[str]:
    """Lines of the sensor list look like "name | maker | …", with a number in front on newer Android."""
    lines = [line for line in answer.splitlines() if line.count("|") >= 2]
    names = [" ".join(part.strip() for part in re.sub(r"^\s*0x[0-9a-fA-F]+\)\s*", "", line).split("|")[:2]) for line in lines]
    return list(dict.fromkeys(names))[:40]


def notes(props: dict[str, str], family: str, ram_mb: int, abis: list[str], lock: str, uid: int, su_files: list[str], system_mb: float) -> list[Note]:
    found: list[Note] = []
    if props.get("ro.build.tags") == "test-keys":
        found.append(Note("The system is signed with test keys.", "On the maker's own Android 4.x this can open a way to copy the storage without root. If this is a custom ROM, it only says so. See references/protect/backup.md."))
    if props.get("ro.build.type") in ("userdebug", "eng"):
        found.append(Note(f"The build type is {props['ro.build.type']}.", "`adb root` may simply work. Try that before anything more complicated."))
    if uid == 0:
        found.append(Note("adb already runs as root.", "The storage can be copied directly with copy_partitions.py."))
    if su_files:
        found.append(Note("A `su` program exists: " + ", ".join(su_files), "The device looks rooted. copy_partitions.py --su can use it; the device may ask on its screen once."))
    if props.get("ro.treble.enabled") == "true":
        found.append(Note("The device supports Treble.", "The maker's driver files are kept apart from the system, so a generic system image may run without a port. See references/choose/routes.md."))
    if lock == "locked":
        found.append(Note("The bootloader is locked.", "A new system needs the maker's official unlock first, which erases the device. See references/protect/bootloader.md."))
    elif lock == "unlocked":
        found.append(Note("The bootloader is unlocked.", "No unlock step is needed."))
    else:
        found.append(Note("This Android doesn't say whether the bootloader is locked.", "Common up to about Android 6. It proves nothing in either direction: some such devices have no lock, others refuse. Ask the bootloader itself; see references/protect/bootloader.md."))
    if (props.get("ro.oem_unlock_supported") == "1" or props.get("sys.oem_unlock_allowed")) and lock != "unlocked":
        found.append(Note("Developer options has an 'OEM unlocking' switch.", "It is only needed once they have decided for a new system. Turning it on erases nothing."))
    if props.get("ro.build.ab_update") == "true" or props.get("ro.boot.slot_suffix"):
        found.append(Note("The device keeps two copies of the system (A/B).", "There is no separate recovery area. Follow the ROM's own install page exactly."))
    if props.get("ro.boot.dynamic_partitions") == "true":
        found.append(Note("The system lives in one 'super' area (dynamic partitions).", "The device came with Android 10 or newer."))
    if abis and not any("64" in abi for abi in abis):
        found.append(Note("A 32-bit device: " + ", ".join(abis) + ".", "It needs a 32-bit system; many current builds are 64-bit only."))
    if any(abi.startswith("x86") for abi in abis):
        found.append(Note("An Intel processor.", "Far fewer systems exist for it."))
    if 0 < ram_mb < 900:
        found.append(Note(f"Memory: {ram_mb} MB.", "Android 8 and newer will be slow or won't fit. Aim lower, or at cleaning up what is there."))
    elif 0 < ram_mb < 1500:
        found.append(Note(f"Memory: {ram_mb} MB.", "Android 8.1 runs with compressed swap; newer versions get tight."))
    if 0 < system_mb < 1100:
        found.append(Note(f"The system area has {system_mb:.0f} MB.", "A new system must fit into it; changing the layout is the riskiest kind of write."))
    if family == "not recognised":
        found.append(Note("The chip family wasn't recognised.", "Look at raw/cpuinfo.txt and raw/getprop.txt and at references/research/which-chip.md."))
    return found


def summarise(answers: dict[str, str], config_saved: bool) -> dict[str, shared.Json]:
    props = properties(answers["getprop"])
    cpu = answers["cpuinfo"]
    abis = [abi for abi in (props.get("ro.product.cpu.abilist") or ",".join(filter(None, (props.get("ro.product.cpu.abi"), props.get("ro.product.cpu.abi2"))))).split(",") if abi]
    chip_names = [name for name in (props.get("ro.mediatek.platform"), props.get("ro.soc.model"), props.get("ro.soc.manufacturer"), props.get("ro.chipname"), props.get("ro.board.platform"), props.get("ro.hardware"), field(cpu, "Hardware"), field(cpu, "vendor_id")) if name]
    family, evidence = chip_family(chip_names)
    ram_mb = number(field(answers["meminfo"], "MemTotal")) // 1024
    sizes = block_sizes(answers["partitions"])
    disk = main_disk(sizes)
    by_name = areas_by_name(answers["by-name"], sizes)
    by_address = areas_by_dumchar(answers["dumchar"])
    by_emmc = [Area(name, node, round(sizes.get(node.rsplit("/", 1)[1], 0) / 1e6, 1)) for name, node in shared.emmc_names(answers["emmc"]).items()]
    areas = by_name or by_address or by_emmc
    system_mb = next((area.size_mb for area in areas if area.name.lower() in ("system", "android", "super")), 0.0)
    lock, lock_said = lock_state(props)
    user = re.search(r"uid=(\d+)", answers["id"])
    uid = int(user.group(1)) if user else -1
    su_files = re.findall(r"(/\S*(?:su|\.magisk))(?:\s|$)", answers["su"]) if not shared.missing(answers["su"]) else []
    battery = answers["battery"]
    size, density = screen(answers)
    modules = [] if shared.missing(answers["modules"]) else [line.split()[0] for line in answers["modules"].splitlines() if line.split()]
    features = set(re.findall(r"^feature:(\S+)", answers["features"], flags=re.MULTILINE))
    kernel = re.search(r"Linux version (\S+)", answers["version"])
    found_notes = notes(props, family, ram_mb, abis, lock, uid, su_files, system_mb if sizes.get(disk, 0) >= LEAST_STORAGE else 0.0)
    if 0 < sizes.get(disk, 0) < LEAST_STORAGE:
        found_notes.append(Note("The storage size this Android states can't be right.", "Don't plan with it. Read raw/partitions.txt, and ask the bootloader before any write."))
    return {
        "read_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "identity": {
            "brand": props.get("ro.product.brand", ""),
            "manufacturer": props.get("ro.product.manufacturer", ""),
            "model": props.get("ro.product.model", ""),
            "code_name": props.get("ro.product.device", ""),
            "board": props.get("ro.product.board", ""),
            "product": props.get("ro.product.name", ""),
            "fingerprint": props.get("ro.build.fingerprint", ""),
        },
        "android": {
            "version": props.get("ro.build.version.release", ""),
            "sdk": number(props.get("ro.build.version.sdk", "")),
            "security_patch": props.get("ro.build.version.security_patch", ""),
            "build_type": props.get("ro.build.type", ""),
            "build_tags": props.get("ro.build.tags", ""),
            "build_id": props.get("ro.build.display.id", ""),
            "build_date": props.get("ro.build.date", ""),
        },
        "chip": {
            "family": family,
            "evidence": evidence,
            "hardware": props.get("ro.hardware", ""),
            "platform": props.get("ro.board.platform", ""),
            "processor": field(cpu, "Processor") or field(cpu, "model name"),
            "cores": cores(answers["cores"], cpu),
            "bits": 64 if any("64" in abi for abi in abis) else 32,
            "kernel_bits": 64 if "64" in answers["machine"] or any("64" in abi for abi in abis) else 32,
            "abis": list(abis),
        },
        "kernel": {"version": kernel.group(1) if kernel else "", "config_saved": config_saved},
        "memory": {"ram_mb": ram_mb, "swap_mb": number(field(answers["meminfo"], "SwapTotal")) // 1024},
        "storage": {
            "disk": disk,
            "size_gb": round(sizes.get(disk, 0) / 1e9, 1),
            "layout_from": "by-name links" if by_name else "/proc/dumchar_info" if by_address else "/proc/emmc" if by_emmc else "not found",
            "areas": [{"name": area.name, "where": area.node, "size_mb": area.size_mb, "holds_user_data": area.name.lower() in USER_DATA} for area in areas],
        },
        "layout": {
            "treble": props.get("ro.treble.enabled", ""),
            "ab_update": props.get("ro.build.ab_update", ""),
            "slot": props.get("ro.boot.slot_suffix", ""),
            "dynamic_partitions": props.get("ro.boot.dynamic_partitions", ""),
            "encryption": props.get("ro.crypto.state", ""),
        },
        "lock": {"state": lock, "said": lock_said},
        "access": {
            "adb_uid": uid,
            "su_files": list(su_files),
            "selinux": "none (this Android has no getenforce)" if shared.missing(answers["getenforce"]) else answers["getenforce"].strip(),
            "debuggable": props.get("ro.debuggable", ""),
        },
        "screen": {"size": size, "density": density},
        "battery": {
            "level": number(field(battery, "level")),
            "state": CHARGE.get(field(battery, "status"), field(battery, "status")),
            "health": HEALTH.get(field(battery, "health"), field(battery, "health")),
            "millivolts": number(field(battery, "voltage")),
            "tenths_of_degree": number(field(battery, "temperature")),
            "technology": field(battery, "technology"),
        },
        "parts": {
            "i2c": i2c_names(answers["i2c"]),
            "input": re.findall(r'^N: Name="([^"]*)"', answers["input"], flags=re.MULTILINE),
            "kernel_modules": list(modules),
            "hal_files": [name for name in listed(answers["hal"]) if name.endswith(".so")],
            "firmware_files": listed(answers["firmware"])[:60],
            "sensors": sensor_names(answers["sensors"]),
        },
        "has": {title: feature in features for title, feature in FEATURES.items()} if features else {},
        "packages": {"from_the_maker": answers["system-packages"].count("package:"), "installed_by_the_person": answers["user-packages"].count("package:")},
        "notes": [{"finding": note.finding, "meaning": note.meaning} for note in found_notes],
        "unanswered": sorted(name for name, answer in answers.items() if shared.missing(answer)),
    }


def section(summary: dict[str, shared.Json], key: str) -> dict[str, shared.Json]:
    found = summary.get(key)
    return found if isinstance(found, dict) else {}


def rows(found: shared.Json) -> list[dict[str, shared.Json]]:
    return [row for row in found if isinstance(row, dict)] if isinstance(found, list) else []


def words(found: shared.Json) -> str:
    return ", ".join(str(one) for one in found) if isinstance(found, list) and found else "none found"


def as_markdown(summary: dict[str, shared.Json]) -> str:
    identity, android, chip = section(summary, "identity"), section(summary, "android"), section(summary, "chip")
    storage, battery, parts, access = section(summary, "storage"), section(summary, "battery"), section(summary, "parts"), section(summary, "access")
    has = section(summary, "has")
    lines = [
        f"# {shared.full_name(str(identity.get('brand')), str(identity.get('model')))}: what the device says about itself",
        "",
        f"Read on {summary.get('read_at')}. Nothing on the device was changed. No serial numbers are in this file; the raw answers in `raw/` are private.",
        "",
        "| | |",
        "|---|---|",
        f"| Maker, model | {shared.full_name(str(identity.get('manufacturer')), str(identity.get('model')))} (brand {identity.get('brand')}) |",
        f"| Names to search for | {', '.join(dict.fromkeys(str(identity.get(key)) for key in ('code_name', 'product', 'board') if identity.get(key)))} (code name, product, board) |",
        f"| Android | {android.get('version')} (SDK {android.get('sdk')}), security patch {android.get('security_patch') or 'not stated'} |",
        f"| Build | {android.get('build_id')}, {android.get('build_type')}, {android.get('build_tags')} |",
        f"| Fingerprint | `{identity.get('fingerprint')}` |",
        f"| Chip family | {chip.get('family')} (from: {chip.get('evidence')}) |",
        f"| Processor | {chip.get('processor')}, {chip.get('cores')} cores, {chip.get('bits')}-bit ({words(chip.get('abis'))}) |",
        f"| Kernel | {section(summary, 'kernel').get('version')}; its configuration {'was saved' if section(summary, 'kernel').get('config_saved') else 'is not readable on the device'} |",
        f"| Memory | {section(summary, 'memory').get('ram_mb')} MB, swap {section(summary, 'memory').get('swap_mb')} MB |",
        f"| Storage | {storage.get('disk')}, {storage.get('size_gb')} GB; {'layout from ' + str(storage.get('layout_from')) if rows(storage.get('areas')) else 'its layout is not readable without root'} |",
        f"| Screen | {section(summary, 'screen').get('size')}, density {section(summary, 'screen').get('density')} |",
        f"| Battery | {battery.get('level')} %, {battery.get('state')}, health {battery.get('health')}, {battery.get('millivolts')} mV |",
        f"| Bootloader lock | {section(summary, 'lock').get('state')} |",
        f"| adb runs as | user number {access.get('adb_uid')}; SELinux: {access.get('selinux')} |",
        f"| Has | {', '.join(title for title, there in has.items() if there) or 'not stated'} |",
        f"| Apps | {section(summary, 'packages').get('from_the_maker')} from the maker, {section(summary, 'packages').get('installed_by_the_person')} installed by the person |",
        "",
        "## What this means",
        "",
    ]
    lines += [f"- **{row.get('finding')}** {row.get('meaning')}" for row in rows(summary.get("notes"))]
    lines += ["", "## Storage areas", "", "| Name | Where | MB | |", "|---|---|---|---|"]
    left_out = {True: "the person's data or the cache", False: ""}
    lines += [f"| {row.get('name')} | `{row.get('where')}` | {row.get('size_mb')} | {left_out[bool(row.get('holds_user_data'))]} |" for row in rows(storage.get("areas"))]
    lines += ["", "## Parts named by the device", "", "Search words for the research, and the checklist for a port.", ""]
    for title, key in (("On the I2C bus", "i2c"), ("Input devices", "input"), ("Sensors", "sensors"), ("Kernel modules", "kernel_modules"), ("Hardware libraries", "hal_files"), ("Firmware files", "firmware_files")):
        lines.append(f"- **{title}:** {words(parts.get(key))}")
    lines += ["", f"Not answered by this device: {words(summary.get('unanswered'))}.", ""]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Read what an Android device says about itself, without changing it.")
    parser.add_argument("--out", required=True, metavar="FOLDER", help="where the report goes, usually DEVICE_FOLDER/1-original/report")
    parser.add_argument("--serial", help="the device's serial as adb lists it; needed when more than one is attached")
    parser.add_argument("--adb", metavar="PATH", help="the adb program to use, when it isn't in PATH")
    parser.add_argument("--base", metavar="FOLDER", help="the revival folder, when it isn't the default")
    parser.add_argument("--json", action="store_true", help="print the summary as JSON instead of the short report")
    args = parser.parse_args()
    adb = shared.find_tool("adb", args.adb, shared.revival_base(args.base).path).path
    if not adb:
        print("adb was not found. Run doctor.py.", file=sys.stderr)
        return 3
    serial, problem = shared.choose_device(adb, args.serial)
    if not serial:
        print(problem, file=sys.stderr)
        return 3
    out = Path(args.out).expanduser()
    (out / "raw").mkdir(parents=True, exist_ok=True)
    answers = read_all(adb, serial, out / "raw")
    if not properties(answers["getprop"]):
        print("The device stopped answering: it gave no properties. Run doctor.py and try again.", file=sys.stderr)
        return 1
    summary = summarise(answers, save_kernel_config(adb, serial, out / "raw", answers["config"]))
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    (out / "summary.md").write_text(as_markdown(summary), encoding="utf-8")
    print(json.dumps(summary, indent=2) if args.json else as_markdown(summary).split("## Storage areas")[0] + f"The full report is in {out / 'summary.md'}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
