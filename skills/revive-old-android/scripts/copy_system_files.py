#!/usr/bin/env python3
"""Copy the maker's system files from a device without root, in checked pieces that survive a lost cable.

Usage:
  python3 scripts/copy_system_files.py --out DEVICE_FOLDER/1-original [--list] [--from FOLDERS]
      [--piece-mb N] [--wait SECONDS] [--serial SERIAL] [--adb PATH] [--base FOLDER] [--json]

For a device whose storage can't be copied: no root, a normal build. Every file under /system,
/vendor, /product and /odm that any program may read is fetched with `adb pull` and compared with a
checksum taken on the device. It only reads there: no restart, no change, nothing of the person's.

THIS IS NOT A BACKUP. The kernel, the bootloader, the recovery, the IMEI and the protected programs
are not in it, so it can't bring a device back. It is a reference, and a source of driver files.

--list       say how many files there are and which are refused; copies nothing
--from A,B   other folders than the four above; the person's data is refused
--piece-mb   size of one piece, 120 by default. A lost connection costs at most the piece in work
--wait       how long to wait for a device that went away, 300 seconds by default

Writes FOLDER/system-files: piece-00.tar and so on, checksums.txt, names-and-links.txt, README.txt.
Started again, it keeps the finished pieces and goes on after them.

Exit code: 0 every readable file is copied and checked (or listed); 1 something is missing, run it
again; 2 wrong arguments; 3 no device is ready, or this Android can't list or check its files.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import tarfile
import time
from pathlib import Path
from typing import IO, NamedTuple

sys.dont_write_bytecode = True  # no build leftovers in the skill folder
import _shared as shared  # noqa: E402

FOLDERS = ("/system", "/vendor", "/product", "/odm")
ALLOWED = re.compile(r"/(system|system_ext|vendor|product|odm|oem|custom)(/(?!\.\.?(/|$))[\w.+-]+)*")
MB = 1_000_000
END = "END-OF-LIST"  # a list without this line was cut short
LONGEST = 3000  # characters in one command; adb on Android 6 and older breaks above about 4000
TRIES = 3
ABOUT = """The readable part of this device's system, copied over the cable without root.

{files} files, {size:.2f} GB. Each file's checksum equals the device's own.
{missing} files that could be read are still missing here.
Not in it: {refused} files and folders that this Android refused, the kernel, the bootloader, the
recovery, the IMEI and radio settings, and anything of the person's.

IT CAN'T RESTORE THE DEVICE. It is a reference and a source of the maker's driver files.
"""


class Listing(NamedTuple):
    files: list[str]
    refused: list[str]


class Phone(NamedTuple):
    adb: str
    serial: str
    wait: float


class Record(NamedTuple):
    md5: str
    piece: str
    path: str


def say(words: str) -> None:
    print(f"{time.strftime('%H:%M:%S')}  {words}", file=sys.stderr, flush=True)


def state_of(phone: Phone) -> str:
    return next((device.state for device in shared.parse_devices(shared.run([phone.adb, "devices", "-l"]).out) if device.serial == phone.serial), "")


def back_again(phone: Phone) -> bool:
    """Wait for a device that went away. False when it didn't come back in time."""
    began, told, restarted = time.monotonic(), "", False
    while True:
        state = state_of(phone)
        if state in shared.READY:
            return True
        gone = time.monotonic() - began
        if gone > phone.wait:
            return False
        if told != (state or "away"):
            told = state or "away"
            say("The device asks on its screen: tick 'Always allow from this computer', then Allow." if state == "unauthorized" else "The device doesn't answer. Waiting. If it stays away: unplug the cable and plug it back in.")
        if not state and gone > 15 and not restarted:
            shared.run([phone.adb, "kill-server"])
            restarted = True
        time.sleep(1)


def ask(phone: Phone, command: str, limit: float = 120.0) -> str | None:
    """An answer that is known to be whole. None when the device gave none."""
    for _ in range(TRIES):
        answer = shared.shell(phone.adb, phone.serial, f"{command}; echo {END}", limit).rstrip()
        if answer.endswith(END):
            return answer[: -len(END)]
        if not back_again(phone):
            return None
    return None


def list_files(phone: Phone, folders: list[str]) -> Listing | None:
    files: list[str] = []
    refused: list[str] = []
    for folder in folders:
        found, errors = ask(phone, f"find {folder} -type f 2>/dev/null"), ask(phone, f"find {folder} -type f 2>&1 >/dev/null")
        if found is None or errors is None:
            return None
        files += [line for line in found.splitlines() if line.startswith(folder + "/")]
        refused += re.findall(r"find: '?(/.+?)'?: Permission denied", errors)
    return Listing(sorted(set(files)), sorted(set(refused)))


def quoted(path: str) -> str:
    return "'" + path.replace("'", "'\\''") + "'"


def groups(paths: list[str]) -> list[list[str]]:
    """As many names together as fit into one command."""
    found: list[list[str]] = []
    room = 0
    for path in paths:
        need = len(quoted(path)) + 1
        if not found or need > room:
            found.append([])
            room = LONGEST
        found[-1].append(path)
        room -= need
    return found


def sums_on_device(phone: Phone, paths: list[str]) -> dict[str, str] | None:
    """The device's own checksums. A file it refuses to read is left out."""
    answer = ask(phone, f"md5sum {' '.join(map(quoted, paths))} 2>/dev/null", limit=300)
    return None if answer is None else {path: md5 for md5, path in re.findall(r"^([0-9a-f]{32})\s+(/.*)$", answer, flags=re.MULTILINE)}


def md5_of(data: IO[bytes]) -> str:
    digest = hashlib.md5(usedforsecurity=False)
    while block := data.read(1 << 20):
        digest.update(block)
    return digest.hexdigest()


def fetch(phone: Phone, path: str, md5: str, target: Path) -> bool:
    for number in range(TRIES):
        target.unlink(missing_ok=True)
        shared.run([phone.adb, "-s", phone.serial, "pull", path, str(target)], limit=120.0 * (number + 1))
        if target.is_file():
            with target.open("rb") as data:
                if md5_of(data) == md5:
                    return True
        if not back_again(phone):
            return False
    return False


class Pieces:
    """The tar files. Each gets its real name, and its lines in checksums.txt, only once it is whole."""

    def __init__(self, folder: Path, size: int) -> None:
        self.folder, self.size = folder, size
        self.records: list[Record] = []
        self.waiting: list[Record] = []
        self.tar: tarfile.TarFile | None = None
        self.name = ""
        self.filled = 0
        listed = folder / "checksums.txt"
        for line in listed.read_text(encoding="utf-8").splitlines() if listed.is_file() else []:
            words = line.split("  ", 2)
            if len(words) == 3 and (folder / words[1]).is_file():
                self.records.append(Record(*words))

    def add(self, path: str, md5: str, local: Path) -> None:
        if self.tar is None:
            used = [int(number) for one in self.records for number in re.findall(r"piece-(\d+)", one.piece)]
            self.name, self.filled = f"piece-{max(used, default=-1) + 1:02d}.tar", 0
            self.tar = tarfile.open(self.folder / f"{self.name}.part", "w", format=tarfile.PAX_FORMAT)
        entry = tarfile.TarInfo(path.lstrip("/"))
        entry.size = local.stat().st_size
        with local.open("rb") as data:
            self.tar.addfile(entry, data)
        self.waiting.append(Record(md5, self.name, path))
        self.filled += entry.size
        if self.filled >= self.size:
            self.close()

    def close(self) -> None:
        if self.tar is None:
            return
        self.tar.close()
        self.tar = None
        (self.folder / f"{self.name}.part").replace(self.folder / self.name)
        self.records += self.waiting
        self.waiting = []
        self.save()
        say(f"{self.name} is finished: {self.filled / MB:.0f} MB. {len(self.records)} files so far.")

    def save(self) -> None:
        (self.folder / "checksums.txt").write_text("".join(f"{one.md5}  {one.piece}  {one.path}\n" for one in self.records), encoding="utf-8")

    def check(self) -> int:
        """Read every piece from the disk again. Lines whose file isn't as it was are dropped. Returns the bytes that are right."""
        right: set[Record] = set()
        size = 0
        for piece in sorted({one.piece for one in self.records}):
            try:
                with tarfile.open(self.folder / piece) as tar:
                    for entry in tar:
                        data = tar.extractfile(entry)
                        if data:
                            right.add(Record(md5_of(data), piece, "/" + entry.name))
                            size += entry.size
            except (OSError, tarfile.TarError):
                say(f"{piece} is damaged.")
        self.records = [one for one in self.records if one in right]
        self.save()
        return size


def copy(phone: Phone, files: list[str], pieces: Pieces) -> tuple[list[str], str]:
    """Fetch what isn't there yet. Returns the files the device refused, and why it stopped early."""
    have = {one.path for one in pieces.records}
    todo = [path for path in files if path not in have]
    refused: list[str] = []
    local = pieces.folder / "file.part"
    if have:
        say(f"{len(have)} files are here from an earlier run.")
    for group in groups(todo):
        if shutil.disk_usage(pieces.folder).free < pieces.size + 1000 * MB:
            return refused, "The computer's disk is almost full."
        sums = sums_on_device(phone, group)
        if sums is None:
            return refused, "The device went away and didn't come back."
        refused += [path for path in group if path not in sums]
        for path, md5 in sums.items():
            if fetch(phone, path, md5, local):
                pieces.add(path, md5, local)
            elif state_of(phone) not in shared.READY:
                return refused, "The device went away and didn't come back."
            local.unlink(missing_ok=True)
    return refused, ""


def run(args: argparse.Namespace) -> tuple[int, dict[str, shared.Json]]:
    folders = [part.strip().rstrip("/") for part in args.folders.split(",") if part.strip()]
    outside = [folder for folder in folders if not ALLOWED.fullmatch(folder)]
    if outside or not folders:
        return 2, {"state": "wrong-folder", "note": f"Only the maker's system folders are copied, never the person's: {', '.join(outside) or 'none given'}."}
    adb = shared.find_tool("adb", args.adb, shared.revival_base(args.base).path).path
    if not adb:
        return 3, {"state": "no-adb", "note": "adb was not found. Run doctor.py."}
    serial, problem = shared.choose_device(adb, args.serial)
    if not serial:
        return 3, {"state": "no-device", "note": problem}
    phone = Phone(adb, serial, args.wait)
    say("Listing the files. This can take a minute.")
    listing = list_files(phone, folders)
    if listing is None:
        return 3, {"state": "no-device", "note": "The device went away while it listed its files. Run doctor.py."}
    packs = groups(listing.files)
    if not any(sums_on_device(phone, pack) for pack in (packs[:1] + packs[-1:])):
        return 3, {"state": "no-list", "note": "This Android can't list its files or make checksums; common before Android 6. See 'No root, but the system can be read' in references/protect/backup.md."}
    if args.list:
        return 0, {"state": "listed", "files": len(listing.files), "refused": list(listing.refused), "note": "Nothing was copied. Single files may still be refused during the copy."}
    out = Path(args.out).expanduser() / "system-files"
    out.mkdir(parents=True, exist_ok=True)
    build, marker = shared.shell(adb, serial, "getprop ro.build.fingerprint").strip(), out / "build.txt"
    if marker.is_file() and marker.read_text(encoding="utf-8").strip() != build:
        return 2, {"state": "other-build", "note": f"{out} holds the files of another device or another version. Choose another folder."}
    marker.write_text(build + "\n", encoding="utf-8")
    pieces = Pieces(out, args.piece_mb * MB)
    refused, problem = copy(phone, listing.files, pieces)
    pieces.close()
    say("Reading everything back from the disk.")
    size = pieces.check()
    have = {one.path for one in pieces.records}
    missing = [path for path in listing.files if path not in have and path not in refused]
    links = None if problem else ask(phone, f"ls -lR {' '.join(folders)} 2>/dev/null")
    if links:
        (out / "names-and-links.txt").write_text(links, encoding="utf-8")
    (out / "README.txt").write_text(ABOUT.format(files=len(have), size=size / 1e9, missing=len(missing), refused=len(refused) + len(listing.refused)), encoding="utf-8")
    note = f"{problem or 'Some files did not arrive whole.'} Run the same command again: the finished pieces are kept." if missing else "Every readable file is copied and checked. This can't restore the device; it is no backup."
    return (1 if missing else 0), {
        "state": "incomplete" if missing else "copied",
        "folder": str(out),
        "files": f"{len(have)} of {len(have) + len(missing)}",
        "gb": round(size / 1e9, 2),
        "pieces": len({one.piece for one in pieces.records}),
        "refused": [*listing.refused, *refused],
        "missing": list(missing),
        "note": note,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Copy the maker's readable system files from a device without root. Only reads there. This is not a backup.")
    parser.add_argument("--out", required=True, metavar="FOLDER", help="where the copy goes, usually DEVICE_FOLDER/1-original")
    parser.add_argument("--list", action="store_true", help="count the files; copy nothing")
    parser.add_argument("--from", dest="folders", default=",".join(FOLDERS), metavar="FOLDERS", help="system folders, separated by commas (default: %(default)s)")
    parser.add_argument("--piece-mb", type=int, default=120, metavar="N", help="size of one piece (default 120)")
    parser.add_argument("--wait", type=float, default=300, metavar="SECONDS", help="how long to wait for a device that went away (default 300)")
    parser.add_argument("--serial", help="the device's serial or its last characters; needed when more than one is attached")
    parser.add_argument("--adb", metavar="PATH", help="the adb program to use, when it isn't in PATH")
    parser.add_argument("--base", metavar="FOLDER", help="the revival folder, when it isn't the default")
    parser.add_argument("--json", action="store_true", help="print one JSON object instead of the report")
    args = parser.parse_args()
    code, result = run(args)
    if args.json:
        print(json.dumps(result, indent=2))
        return code
    for key, value in result.items():
        shown = f"{len(value)}: {', '.join(map(str, value[:5]))}{' ...' if len(value) > 5 else ''}" if isinstance(value, list) and value else value
        if shown not in ("", []):
            print(f"{key:<12}{shown}")
    return code


if __name__ == "__main__":
    sys.exit(main())
