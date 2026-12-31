#!/usr/bin/env python3
"""Copy the firmware areas of an Android device to the computer and check every copy.

Usage:
  python3 scripts/copy_partitions.py --out FOLDER [--serial SERIAL] [--list] [--only NAMES]
      [--whole] [--with-data] [--adb-root] [--su] [--via-device-storage] [--retries N] [--stall SECONDS]
      [--adb PATH] [--base FOLDER] [--json]

Needs root access on the device, and only reads there. Without an option it uses root only when
adb already runs as root (a recovery, or after `adb root`). --adb-root runs `adb root` first,
which works on userdebug and eng builds. --su reads through the device's `su` program; the device
may then ask on its screen once, so use it while the person is at the device.

What is copied:
  default       every named area except the person's data and the cache, the storage chip's boot
                areas, and the first megabyte of the storage (the partition table)
  --whole       one image of the whole storage instead: as large as the storage, and it includes
                the person's files
  --with-data   also the areas that hold the person's data
  --only A,B    only these areas
  --list        show the areas and what would be copied; copies nothing

Copies go to FOLDER/partitions. Areas that identify this one device (IMEI, calibration) and
anything with the person's data go to FOLDER/private. manifest.json and SHA256SUMS in FOLDER
describe every file. A copy counts as checked when its size is exact and its checksum equals one
taken on the device or, where the device has no checksum program, the content of a second read.

A run that was interrupted can be started again: finished areas are kept, a partly copied one
continues where it stopped.

--via-device-storage is for old devices where adb can't carry binary data (before Android 5) and
adb itself isn't root. Each area is written to one file on the device's shared storage, pulled,
and the file removed. It is the only mode that writes anything on the device. Ask first.

Exit code: 0 everything asked for is copied and checked; 1 an area couldn't be read or failed its
check; 2 wrong arguments; 3 no device, no root access, or not enough room on this computer.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

sys.dont_write_bytecode = True  # no build leftovers in the skill folder
import _shared as shared  # noqa: E402

MIB = 1 << 20
PROBE = "revive-probe"
BY_NAME = "ls -l /dev/block/platform/*/by-name /dev/block/platform/*/*/by-name /dev/block/by-name /dev/block/bootdevice/by-name 2>/dev/null"
USER_DATA = ("userdata", "usrdata", "data", "cache", "fat", "media", "sdcard")
# Areas that exist once, in this one device: IMEI, radio calibration, addresses, lock state, account lock.
IDENTITY = re.compile(
    r"^(nvram|nvdata|nvcfg|pro_?info|protect[_fs12]*|seccfg|modemst\d|fsg|fsc|persist|efs\d?|sec_efs|cpefs|param|frp|persistent|config|devinfo|keystore|ssd|otp|prodnv|\w*fixnv\d?|\w*runtimenv\d?)$"
)
TEMPORARY = "revive-copy.tmp"


class Area(NamedTuple):
    name: str
    node: str  # the device file it is read from
    offset: int  # bytes into that file
    size: int  # bytes
    whole: bool  # the area is the whole device file
    private: bool
    user_data: bool
    skip: str  # why it can't be copied, or ""


class Access(NamedTuple):
    adb: str
    serial: str
    wrap: str  # "" when adb is root, else the su call with {} for the command
    stream: bool  # adb exec-out carries binary data
    hasher: str  # sha256sum, md5sum, md5 or ""
    via: str  # a folder on the device for --via-device-storage, or ""


class Copy(NamedTuple):
    name: str
    file: str
    node: str
    offset: int
    size: int
    sha256: str
    checked: str
    private: bool


class Watchdog(threading.Thread):
    """Stops a transfer that has gone quiet, so a hung USB connection ends as a retry."""

    def __init__(self, process: subprocess.Popen[bytes], stall: float) -> None:
        super().__init__(daemon=True)
        self.process, self.stall, self.last = process, stall, time.monotonic()

    def fed(self) -> None:
        self.last = time.monotonic()

    def run(self) -> None:
        while self.process.poll() is None:
            if time.monotonic() - self.last > self.stall:
                self.process.kill()
                return
            time.sleep(0.5)


def as_root(access: Access, command: str) -> str:
    return access.wrap.format(command) if access.wrap else command


def ask(access: Access, command: str, limit: float = 30.0) -> str:
    return shared.shell(access.adb, access.serial, as_root(access, command), limit=limit)


def root_wrap(adb: str, serial: str, adb_root: bool, use_su: bool) -> tuple[str | None, str]:
    """How to run a command as root: "" directly, a su call, or None with the reason there is no way."""
    if "uid=0" in shared.shell(adb, serial, "id"):
        return "", ""
    if adb_root:
        shared.run([adb, "-s", serial, "root"], limit=30)
        shared.run([adb, "-s", serial, "wait-for-device"], limit=60)
        if "uid=0" in shared.shell(adb, serial, "id"):
            return "", ""
    if use_su:
        for wrap in ("su -c '{}'", "su 0 sh -c '{}'"):
            if "uid=0" in shared.shell(adb, serial, wrap.format("id"), limit=60):
                return wrap, ""
        return None, "`su` didn't give root. If the device asked on its screen, the person has to allow it; then run this again."
    tried = " `adb root` was refused, as on every normal (user) build." if adb_root else ""
    return None, f"adb doesn't run as root on this device.{tried} Options: --adb-root on a userdebug or eng build, --su on a rooted device, or another way from references/protect/backup.md."


def carries_binary(adb: str, serial: str) -> bool:
    try:
        done = subprocess.run([adb, "-s", serial, "exec-out", "echo", PROBE], check=False, capture_output=True, timeout=20, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return done.stdout == f"{PROBE}\n".encode()


def find_hasher(access: Access) -> str:
    probes = (("sha256sum", hashlib.sha256), ("md5sum", hashlib.md5))
    for name, make in probes:
        if make(f"{PROBE}\n".encode()).hexdigest() in ask(access, f"echo {PROBE} | {name}"):
            return name
    return "md5" if re.match(r"^[0-9a-f]{32}\s", ask(access, "md5 /proc/version")) else ""


def is_user_data(name: str) -> bool:
    return name.lower() in USER_DATA


def area(name: str, node: str, offset: int, size: int, whole: bool, skip: str = "") -> Area:
    private = bool(IDENTITY.match(name.lower())) or is_user_data(name)
    return Area(re.sub(r"[^A-Za-z0-9._-]", "_", name), node, offset, size, whole, private, is_user_data(name), skip)


def node_sizes(access: Access) -> dict[str, int]:
    found = re.findall(r"^\s*\d+\s+\d+\s+(\d+)\s+(\S+)\s*$", ask(access, "cat /proc/partitions"), flags=re.MULTILINE)
    return {name: int(blocks) * 1024 for blocks, name in found}


def disks(sizes: dict[str, int]) -> list[str]:
    """The storage chips: mmcblk0 on most old devices, sda to sdf on newer ones. A memory card is left out."""
    if "mmcblk0" in sizes:
        return ["mmcblk0"]
    return sorted(name for name in sizes if re.fullmatch(r"sd[a-z]", name))


def named_areas(access: Access, sizes: dict[str, int]) -> list[Area]:
    """From the by-name links, or on old MediaTek from /proc/dumchar_info, which gives addresses on mmcblk0, or from /proc/emmc."""
    links = dict(re.findall(r"(\S+) -> (/dev/block/\S+)\s*$", ask(access, BY_NAME), flags=re.MULTILINE))
    if links:
        return [area(name, node, 0, sizes.get(node.rsplit("/", 1)[1], 0), True, "" if node.rsplit("/", 1)[1] in sizes else "its size is unknown") for name, node in sorted(links.items())]
    rows = re.findall(r"^(\S+)\s+0x([0-9a-fA-F]+)\s+0x([0-9a-fA-F]+)\s+\d+\s+(\S+)\s*$", ask(access, "cat /proc/dumchar_info"), flags=re.MULTILINE)
    if not rows:
        named = shared.emmc_names(ask(access, "cat /proc/emmc"))
        return [area(name, node, 0, sizes[node.rsplit("/", 1)[1]], True) for name, node in named.items() if node.rsplit("/", 1)[1] in sizes]
    found: list[Area] = []
    for name, size_hex, start_hex, node in rows:
        size, start, device = int(size_hex, 16), int(start_hex, 16), node.rsplit("/", 1)[-1]
        if re.fullmatch(r"mmcblk0p\d+", device):
            found.append(area(name, node, 0, sizes.get(device, size), True))
        elif device == "mmcblk0" and start + size <= sizes.get("mmcblk0", 0):
            found.append(area(name, node, start, size, False))
        elif device == "mmcblk0":
            found.append(area(name, node, start, size, False, "its address lies outside the storage: a bookkeeping entry, not an area"))
        else:
            found.append(area(name, node, start, size, False, "it lives in the storage chip's boot area, which is copied as mmcblk0boot0"))
    return found


def extra_areas(sizes: dict[str, int]) -> list[Area]:
    found = [area(name, f"/dev/block/{name}", 0, sizes[name], True) for name in sorted(sizes) if re.fullmatch(r"mmcblk0boot\d", name)]
    for disk in disks(sizes):
        found.append(area(f"partition-table-{disk}", f"/dev/block/{disk}", 0, min(MIB, sizes[disk]), sizes[disk] <= MIB))
    return found


def whole_areas(sizes: dict[str, int]) -> list[Area]:
    found = [area(name, f"/dev/block/{name}", 0, sizes[name], True)._replace(private=True) for name in disks(sizes)]
    return found + [one for one in extra_areas(sizes) if one.name.startswith("mmcblk0boot")]


def chosen(areas: list[Area], only: list[str], with_data: bool) -> list[Area]:
    if only:
        return [one for one in areas if one.name in only]
    return [one for one in areas if with_data or not one.user_data]


def dd(one: Area, done: int) -> str:
    """Read the area from byte `done` on. Whole device files are read to their end in megabytes."""
    if one.whole:
        return f"dd if={one.node} bs={MIB} skip={done // MIB} 2>/dev/null"
    start, left = one.offset + done, one.size - done
    block = next(size for size in (MIB, 65536, 4096, 512, 1) if start % size == 0 and left % size == 0)
    return f"dd if={one.node} bs={block} skip={start // block} count={left // block} 2>/dev/null"


def blocks(access: Access, command: str, stall: float) -> Iterator[bytes]:
    process = subprocess.Popen([access.adb, "-s", access.serial, "exec-out", as_root(access, command)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    watchdog = Watchdog(process, stall)
    watchdog.start()
    try:
        while process.stdout is not None:
            block = os.read(process.stdout.fileno(), MIB)
            if not block:
                break
            watchdog.fed()
            yield block
    finally:
        process.kill()
        process.wait()


def stream_into(access: Access, one: Area, part: Path, stall: float) -> None:
    have = part.stat().st_size if part.exists() else 0
    have -= have % MIB  # continue on a whole megabyte
    with part.open("r+b" if part.exists() else "wb") as out:
        out.truncate(have)
        out.seek(have)
        for block in blocks(access, dd(one, have), stall):
            out.write(block)
            have += len(block)
            if have > one.size:
                return  # more than the area holds: the size check will refuse it


def pull_into(access: Access, source: str, part: Path, size: int) -> None:
    if part.exists():
        part.unlink()
    shared.run([access.adb, "-s", access.serial, "pull", source, str(part)], limit=120 + size / 200_000)


def through_device_storage(access: Access, one: Area, part: Path) -> str:
    """Old devices only: write the area to one file on the shared storage, pull it, remove it."""
    there = f"{access.via}/{TEMPORARY}"
    command = dd(one, 0).replace(" 2>/dev/null", "").replace("dd if=", f"dd of={there} if=")
    said = ask(access, command, limit=120 + one.size / 200_000)
    pull_into(access, there, part, one.size)
    ask(access, f"rm {there}")
    if not shared.missing(ask(access, f"ls {there}")):
        return f"the temporary file {there} could not be removed from the device; remove it by hand"
    return "" if part.exists() else f"the device couldn't write the temporary file: {' '.join(said.split())[:200]}"


def digests(path: Path) -> tuple[str, str]:
    sha, md = hashlib.sha256(), hashlib.md5(usedforsecurity=False)  # md5 only to compare with old devices' own tool
    with path.open("rb") as data:
        block = data.read(MIB)
        while block:
            sha.update(block)
            md.update(block)
            block = data.read(MIB)
    return sha.hexdigest(), md.hexdigest()


def device_digest(access: Access, one: Area) -> str:
    """The checksum the device itself computes for the area, or "" when it has no program for that."""
    limit = 120 + one.size / 500_000
    if access.hasher == "md5":
        answer = ask(access, f"md5 {one.node}", limit) if one.whole else ""
    elif access.hasher:
        answer = ask(access, f"{access.hasher} {one.node}" if one.whole else f"{dd(one, 0)} | {access.hasher}", limit)
    else:
        return ""
    found = re.match(r"^([0-9a-f]{64}|[0-9a-f]{32})\b", answer.strip())
    return found.group(1) if found else ""


def second_read(access: Access, one: Area, part: Path, stall: float) -> str:
    """SHA-256 of a fresh read, for devices that can't compute a checksum themselves."""
    if access.stream:
        digest = hashlib.sha256()
        for block in blocks(access, dd(one, 0), stall):
            digest.update(block)
        return digest.hexdigest()
    again = part.with_name(part.name + ".second")
    if access.wrap == "" and one.whole:
        pull_into(access, one.node, again, one.size)
    else:
        through_device_storage(access, one, again)
    found = digests(again)[0] if again.exists() else ""
    if again.exists():
        again.unlink()
    return found


def check(access: Access, one: Area, part: Path, stall: float) -> tuple[str, str]:
    """(how it was checked, "") or ("", what is wrong)."""
    if not part.exists() or part.stat().st_size != one.size:
        return "", f"{part.stat().st_size if part.exists() else 0} of {one.size} bytes arrived"
    sha, md = digests(part)
    theirs = device_digest(access, one)
    if theirs:
        return (f"size, and {access.hasher} on the device", "") if theirs in (sha, md) else ("", "the checksum on the device differs from the copy's")
    return ("size, and a second read with equal content", "") if second_read(access, one, part, stall) == sha else ("", "two reads of the area differ")


def transport(access: Access, one: Area) -> str:
    if access.stream:
        return "stream"
    if access.wrap == "" and one.whole:
        return "pull"
    return "device-storage" if access.via else ""


def copy(access: Access, one: Area, target: Path, retries: int, stall: float) -> tuple[str, str]:
    """Copy one area and check it. Returns (how it was checked, "") or ("", the problem)."""
    part = target.with_name(target.name + ".part")
    how = transport(access, one)
    if not how:
        return "", "adb can't carry binary data from this Android and isn't root itself. Ask the person, then use --via-device-storage."
    problem = ""
    for _attempt in range(retries + 1):
        problem = ""
        if how == "stream":
            stream_into(access, one, part, stall)
        elif how == "pull":
            pull_into(access, one.node, part, one.size)
        else:
            problem = through_device_storage(access, one, part)
        checked, problem = check(access, one, part, stall) if not problem else ("", problem)
        if checked:
            part.replace(target)
            return checked, ""
        if part.exists() and part.stat().st_size >= one.size:
            part.unlink()  # complete but wrong: start this area again
        shared.run([access.adb, "-s", access.serial, "wait-for-device"], limit=90)
    return "", problem


def kept(manifest: dict[str, shared.Json], one: Area, target: Path) -> Copy | None:
    """An area that an earlier run already copied and checked."""
    entries = manifest.get("areas")
    for entry in entries if isinstance(entries, list) else []:
        if not isinstance(entry, dict):
            continue
        same = (entry.get("name"), entry.get("node"), entry.get("offset"), entry.get("size")) == (one.name, one.node, one.offset, one.size)
        if same and target.is_file() and target.stat().st_size == one.size:
            return Copy(one.name, str(entry.get("file")), one.node, one.offset, one.size, str(entry.get("sha256")), str(entry.get("checked")), one.private)
    return None


def write_records(out: Path, device: dict[str, shared.Json], access: Access, copies: list[Copy], failed: list[dict[str, shared.Json]]) -> None:
    manifest: dict[str, shared.Json] = {
        "made_with": "copy_partitions.py",
        "updated": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "device": device,
        "root": "su" if access.wrap else "adb",
        "areas": [dict(one._asdict()) for one in copies],
        "not_copied": list(failed),
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (out / "SHA256SUMS").write_text("".join(f"{digest}  {name}\n" for name, digest in sorted((one.file, one.sha256) for one in copies)), encoding="utf-8")


def device_facts(access: Access) -> dict[str, shared.Json]:
    keys = {"brand": "ro.product.brand", "model": "ro.product.model", "code_name": "ro.product.device", "android": "ro.build.version.release", "fingerprint": "ro.build.fingerprint"}
    return {name: shared.shell(access.adb, access.serial, f"getprop {key}").strip() for name, key in keys.items()}


def listing(areas: list[Area], picked: list[Area]) -> list[dict[str, shared.Json]]:
    names = {one.name for one in picked}
    return [
        {
            "name": one.name,
            "mb": round(one.size / 1e6, 1),
            "where": one.node if one.whole else f"{one.node} at {one.offset:#x}",
            "goes_to": ("private" if one.private else "partitions") if one.name in names and not one.skip else "",
            "note": one.skip or ("" if one.name in names else "holds the person's data; add --with-data to copy it" if one.user_data else "not asked for"),
        }
        for one in areas
    ]


def run(args: argparse.Namespace) -> tuple[int, dict[str, shared.Json]]:
    adb = shared.find_tool("adb", args.adb, shared.revival_base(args.base).path).path
    if not adb:
        return 3, {"state": "no-adb", "note": "adb was not found. Run doctor.py."}
    serial, problem = shared.choose_device(adb, args.serial)
    if not serial:
        return 3, {"state": "no-device", "note": problem}
    wrap, problem = root_wrap(adb, serial, args.adb_root, args.su)
    if wrap is None:
        return 3, {"state": "no-root", "note": problem}
    via = (shared.shell(adb, serial, "echo $EXTERNAL_STORAGE").strip() or "/sdcard") if args.via_device_storage else ""
    access = Access(adb, serial, wrap, carries_binary(adb, serial), "", via)
    access = access._replace(hasher=find_hasher(access))
    sizes = node_sizes(access)
    named = [] if args.whole else named_areas(access, sizes)
    areas = whole_areas(sizes) if args.whole else named + extra_areas(sizes)
    only = [name.strip() for name in args.only.split(",") if name.strip()] if args.only else []
    unknown = sorted(set(only) - {one.name for one in areas})
    if unknown:
        return 2, {"state": "unknown-areas", "note": "No area with this name: " + ", ".join(unknown), "areas": listing(areas, [])}
    picked = [one for one in chosen(areas, only, args.with_data) if not one.skip]
    if not picked:
        return 1, {"state": "no-layout", "note": "The device named no storage areas. Try --whole, or see references/protect/backup.md.", "areas": listing(areas, [])}
    if not named and not args.whole and not only:
        return 1, {"state": "no-names", "note": "The names of the storage areas couldn't be read, so a copy by name would miss almost everything. Nothing was copied. Use --whole: one image of everything, the person's files included.", "areas": listing(areas, [])}
    if args.list:
        return 0, {"state": "listed", "root": "su" if wrap else "adb", "binary_over_adb": access.stream, "checksum_on_device": access.hasher or "none", "areas": listing(areas, picked)}
    out = Path(args.out).expanduser()
    for sub in ("partitions", "private"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    try:
        loaded = json.loads((out / "manifest.json").read_text(encoding="utf-8")) if (out / "manifest.json").is_file() else {}
    except ValueError:
        loaded = {}
    manifest: dict[str, shared.Json] = loaded if isinstance(loaded, dict) else {}
    targets = {one.name: out / ("private" if one.private else "partitions") / f"{one.name}.img" for one in picked}
    earlier = {one.name: kept(manifest, one, targets[one.name]) for one in picked}
    needed = sum(one.size for one in picked if not earlier[one.name])
    free = shutil.disk_usage(out).free
    if needed + 500 * MIB > free:
        return 3, {"state": "no-room", "note": f"The copy needs {needed / 1e9:.1f} GB; {free / 1e9:.1f} GB are free where {out} is."}
    if not any(transport(access, one) for one in picked if not earlier[one.name]) and not all(earlier.values()):
        return 3, {"state": "no-way", "note": "adb can't carry binary data from this Android (it is older than 5) and isn't root itself. Ask the person, then add --via-device-storage: each area passes through one temporary file on the device's shared storage."}
    device = device_facts(access)
    copies: list[Copy] = []
    failed: list[dict[str, shared.Json]] = [{"name": one.name, "reason": one.skip} for one in areas if one.skip and (not only or one.name in only)]
    for one in picked:
        before = earlier[one.name]
        if before:
            copies.append(before)
            print(f"{one.name:<24}{one.size / 1e6:>10.1f} MB  kept from an earlier run", file=sys.stderr, flush=True)
            continue
        checked, problem = copy(access, one, targets[one.name], args.retries, args.stall)
        if checked:
            relative = targets[one.name].relative_to(out).as_posix()
            copies.append(Copy(one.name, relative, one.node, one.offset, one.size, digests(targets[one.name])[0], checked, one.private))
        else:
            failed.append({"name": one.name, "reason": problem})
        print(f"{one.name:<24}{one.size / 1e6:>10.1f} MB  {'checked: ' + checked if checked else 'FAILED: ' + problem}", file=sys.stderr, flush=True)
        write_records(out, device, access, copies, failed)
    write_records(out, device, access, copies, failed)
    missed = [entry for entry in failed if entry["name"] in targets]
    note = "Some areas are not copied; the backup is not complete." if missed else "Every area asked for is copied and checked. Next: check that the copy makes sense (references/protect/backup.md), then device_folder.py seal."
    result: dict[str, shared.Json] = {"state": "incomplete" if missed else "copied", "folder": str(out), "copied": len(copies), "bytes": sum(one.size for one in copies), "not_copied": list(failed), "note": note}
    return (1 if missed else 0), result


def main() -> int:
    parser = argparse.ArgumentParser(description="Copy the firmware areas of an Android device to the computer and check every copy. Needs root access on the device; only reads there.")
    parser.add_argument("--out", required=True, metavar="FOLDER", help="where the copy goes, usually DEVICE_FOLDER/1-original")
    parser.add_argument("--serial", help="the device's serial as adb lists it; needed when more than one is attached")
    parser.add_argument("--list", action="store_true", help="show the areas and what would be copied; copy nothing")
    parser.add_argument("--only", metavar="NAMES", help="only these areas, separated by commas")
    parser.add_argument("--whole", action="store_true", help="one image of the whole storage instead of single areas")
    parser.add_argument("--with-data", action="store_true", help="also the areas that hold the person's data")
    parser.add_argument("--adb-root", action="store_true", help="run `adb root` first (userdebug and eng builds)")
    parser.add_argument("--su", action="store_true", help="read through the device's su program; the device may ask on its screen once")
    parser.add_argument("--via-device-storage", action="store_true", help="old devices: pass each area through one temporary file on the device's shared storage. Ask the person first")
    parser.add_argument("--retries", type=int, default=5, metavar="N", help="how often an area is tried again after a lost connection (default 5)")
    parser.add_argument("--stall", type=float, default=90, metavar="SECONDS", help="stop a transfer that has sent nothing for this long and try again (default 90)")
    parser.add_argument("--adb", metavar="PATH", help="the adb program to use, when it isn't in PATH")
    parser.add_argument("--base", metavar="FOLDER", help="the revival folder, when it isn't the default")
    parser.add_argument("--json", action="store_true", help="print one JSON object instead of the report")
    args = parser.parse_args()
    code, result = run(args)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        rows = result.get("areas")
        for row in rows if isinstance(rows, list) else []:
            if isinstance(row, dict):
                print(f"{row.get('name')!s:<24}{row.get('mb')!s:>10} MB  {row.get('where')!s:<44}{row.get('goes_to') or '-'!s:<12}{row.get('note')}")
        missed = result.get("not_copied")
        for row in missed if isinstance(missed, list) else []:
            if isinstance(row, dict):
                print(f"not copied: {row.get('name')}: {row.get('reason')}")
        print("\n".join(f"{key:<20}{value}" for key, value in result.items() if key not in ("areas", "not_copied") and value not in ("", [])))
    return code


if __name__ == "__main__":
    sys.exit(main())
