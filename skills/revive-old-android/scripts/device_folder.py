#!/usr/bin/env python3
"""Make and keep the folder that holds one device's backup, research and log.

Usage:
  python3 scripts/device_folder.py where [--base FOLDER] [--json]
  python3 scripts/device_folder.py create --brand BRAND --model MODEL [--base FOLDER] [--json]
  python3 scripts/device_folder.py log DEVICE_FOLDER "TEXT"
  python3 scripts/device_folder.py seal DEVICE_FOLDER [--json]

where    says where device folders go on this computer and how much room is free. Changes nothing.
create   makes BASE/<brand>-<model>/ with its sub-folders and starter files. Existing files are
         never overwritten, so it is safe to run twice.
log      adds one dated line to log.md. Use it for every step that changes the device.
seal     checks every file in 1-original/ against SHA256SUMS, adds the files not listed yet, and
         makes the files read-only. Refuses when a listed file changed or is gone.

BASE is the folder "android-revival" on the desktop. When the desktop is synced to a cloud
service, it is in the home folder instead, because the backup holds the device's identity.
--base or the environment variable ANDROID_REVIVAL_BASE choose another place.

Exit code: 0 done; 1 the folder isn't a device folder, or seal found a difference; 2 wrong arguments.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True  # no build leftovers in the skill folder
import _shared as shared  # noqa: E402

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FOLDERS = ("1-original/report", "1-original/partitions", "1-original/private", "2-research/downloads", "3-work", "4-installed")
STARTERS = {"README.txt": "folder-readme.txt", "status.md": "status.md", "2-research/sources.md": "sources.md", "2-research/decision.md": "decision.md", "2-research/hardware.md": "hardware.md"}
LOG_HEAD = "# {device}: log\n\nEvery step that changed the device, oldest first. Reading and research don't belong here.\n\n"
SUMS = "SHA256SUMS"


def slug(words: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", words.lower()).strip("-")


def folder_name(brand: str, model: str) -> str:
    """iBall + "iBall Slide 3G" gives iball-slide-3g, not iball-iball-slide-3g."""
    first, second = slug(brand), slug(model)
    return second if second.startswith(first + "-") or not first else f"{first}-{second}".strip("-")


def device_name(brand: str, model: str) -> str:
    """The name for people, with the brand said once."""
    brand, model = brand.strip(), model.strip()
    return model if model.lower().startswith(brand.lower() + " ") or not brand else f"{brand} {model}".strip()


def free_gb(folder: Path) -> float:
    there = next(parent for parent in (folder, *folder.parents) if parent.exists())
    return round(shutil.disk_usage(there).free / 1e9, 1)


def where(base: shared.Base) -> dict[str, shared.Json]:
    devices: list[shared.Json] = sorted(one.name for one in base.path.iterdir() if (one / "log.md").is_file()) if base.path.is_dir() else []
    return {"base": str(base.path), "why": base.why, "exists": base.path.is_dir(), "free_gb": free_gb(base.path), "device_folders": devices}


def create(base: shared.Base, brand: str, model: str) -> dict[str, shared.Json]:
    name = folder_name(brand, model)
    if not name:
        return {"state": "failed", "note": "Brand and model gave no usable folder name. Use letters and digits."}
    folder = base.path / name
    fresh = not folder.exists()
    for sub in FOLDERS:
        (folder / sub).mkdir(parents=True, exist_ok=True)
    if fresh and os.name == "posix":
        folder.chmod(0o700)  # the backup is private to this user
    device = device_name(brand, model)
    made: list[shared.Json] = []
    texts = {target: (ASSETS / source).read_text(encoding="utf-8") for target, source in STARTERS.items()}
    texts["log.md"] = LOG_HEAD
    for target, content in texts.items():
        if not (folder / target).exists():
            filled = content.replace("{{DEVICE}}", device).replace("{device}", device).replace("{{DATE}}", time.strftime("%Y-%m-%d"))
            (folder / target).write_text(filled, encoding="utf-8")
            made.append(target)
    return {
        "state": "created" if fresh else "already-there",
        "folder": str(folder),
        "why": base.why,
        "free_gb": free_gb(folder),
        "made": made,
        "note": "Tell the person where this folder is and that it must be kept. A whole-storage copy needs as much room as the device has.",
    }


def is_device_folder(folder: Path) -> bool:
    return (folder / "log.md").is_file() and (folder / "1-original").is_dir()


def log(folder: Path, words: str) -> dict[str, shared.Json]:
    if not is_device_folder(folder):
        return {"state": "failed", "note": f"{folder} is not a device folder (no log.md and 1-original/). Make it with: device_folder.py create"}
    line = f"- {time.strftime('%Y-%m-%d %H:%M %z')}  {' '.join(words.split())}\n"
    with (folder / "log.md").open("a", encoding="utf-8") as out:
        out.write(line)
    return {"state": "logged", "line": line.strip()}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as data:
        block = data.read(1 << 20)
        while block:
            digest.update(block)
            block = data.read(1 << 20)
    return digest.hexdigest()


def listed_sums(sums: Path) -> dict[str, str]:
    if not sums.is_file():
        return {}
    pairs = [line.split(None, 1) for line in sums.read_text(encoding="utf-8").splitlines() if line.strip()]
    return {pair[1].strip().lstrip("*"): pair[0] for pair in pairs if len(pair) == 2}


def seal(folder: Path) -> dict[str, shared.Json]:
    original = folder / "1-original"
    if not is_device_folder(folder):
        return {"state": "failed", "note": f"{folder} is not a device folder (no log.md and 1-original/)."}
    copies = [one for sub in ("partitions", "private") for one in (original / sub).rglob("*") if one.is_file()]
    if not copies:
        return {"state": "failed", "note": "Nothing to seal: 1-original/partitions and 1-original/private are empty. Make the backup first."}
    known = listed_sums(original / SUMS)
    files = sorted(one for one in original.rglob("*") if one.is_file() and one.name != SUMS and not one.name.endswith(".part"))
    now = {one.relative_to(original).as_posix(): sha256(one) for one in files}
    changed: list[shared.Json] = sorted(name for name, digest in known.items() if name in now and now[name] != digest)
    gone: list[shared.Json] = sorted(name for name in known if name not in now)
    if changed or gone:
        return {"state": "failed", "changed": changed, "gone": gone, "note": "Files differ from SHA256SUMS. The backup can't be trusted as it is; find out why before anything is written to the device."}
    if now != known:
        if (original / SUMS).exists():
            (original / SUMS).chmod(stat.S_IREAD | stat.S_IWRITE)
        (original / SUMS).write_text("".join(f"{digest}  {name}\n" for name, digest in sorted(now.items())), encoding="utf-8")
    for one in [*files, original / SUMS]:
        one.chmod(one.stat().st_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))
    log(folder, f"sealed 1-original: {len(files)} files checked against SHA256SUMS and made read-only")
    added: list[shared.Json] = sorted(name for name in now if name not in known)
    return {"state": "sealed", "files": len(files), "added_to_sums": added, "note": "Now have a second copy of 1-original/ made on another disk, before the first write to the device."}


def main() -> int:
    parser = argparse.ArgumentParser(description="Make and keep the folder that holds one device's backup, research and log.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, about in (("where", "say where device folders go; changes nothing"), ("create", "make the folder for one device")):
        command = commands.add_parser(name, help=about)
        command.add_argument("--base", metavar="FOLDER", help="the revival folder, when it isn't the default")
        command.add_argument("--json", action="store_true", help="print one JSON object")
        if name == "create":
            command.add_argument("--brand", required=True, help="the maker, as the device reports it")
            command.add_argument("--model", required=True, help="the model name or number")
    log_command = commands.add_parser("log", help="add one dated line to log.md")
    log_command.add_argument("folder", metavar="DEVICE_FOLDER")
    log_command.add_argument("text", metavar="TEXT", help="what was done, in one line")
    sealing = commands.add_parser("seal", help="check 1-original/ against SHA256SUMS and make it read-only")
    sealing.add_argument("folder", metavar="DEVICE_FOLDER")
    sealing.add_argument("--json", action="store_true", help="print one JSON object")
    args = parser.parse_args()
    if args.command == "where":
        found = where(shared.revival_base(args.base))
    elif args.command == "create":
        found = create(shared.revival_base(args.base), args.brand, args.model)
    elif args.command == "log":
        found = log(Path(args.folder).expanduser(), args.text)
    else:
        found = seal(Path(args.folder).expanduser())
    if getattr(args, "json", False):
        print(json.dumps(found, indent=2))
    else:
        print("\n".join(f"{key:<14}{', '.join(map(str, value)) if isinstance(value, list) else value}" for key, value in found.items() if value not in ("", [])))
    return 1 if found.get("state") == "failed" else 0


if __name__ == "__main__":
    sys.exit(main())
