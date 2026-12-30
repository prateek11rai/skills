#!/usr/bin/env python3
"""Name the two repositories of a port, and write the card that lets others find them.

Usage:
  python3 scripts/repos.py names DEVICE_FOLDER --android 8.1 --system lineage-15.1 [--where FOLDER]
                                 [--maker MAKER] [--code CODENAME] [--json]
  python3 scripts/repos.py card DEVICE_FOLDER REPO --android 8.1 --system lineage-15.1
                                --state STATE [--kernel-repo URL] [--kernel-commit HASH] [--sibling TEXT]
                                [--maker MAKER] [--code CODENAME]

names   prints the names, places and default branches of the kernel and the device repository.
        Changes nothing. They go into DEVICE_FOLDER/3-work unless --where names another folder.
card    writes REPO/revival.json: which device, which system, which kernel, how far it works. It holds
        nothing that belongs to this one device or its owner.

STATE is one of: started, boots, partly, works.

Exit code: 0 done; 1 the device isn't known well enough; 2 wrong arguments.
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

TOPIC = "revive-old-android"
STATES = ("started", "boots", "partly", "works")
SKILL = Path(__file__).resolve().parent.parent / "SKILL.md"


class Known(NamedTuple):
    maker: str
    code: str
    brand: str
    model: str
    board: str
    chip: str
    android: str


def part(words: str) -> str:
    """One part of a repository name: lower case letters and digits only."""
    return re.sub(r"[^a-z0-9]+", "", words.lower())


def text_of(found: shared.Json, group: str, key: str) -> str:
    inner = found.get(group) if isinstance(found, dict) else None
    value = inner.get(key) if isinstance(inner, dict) else None
    return value if isinstance(value, str) else ""


def known(folder: Path, maker: str, code: str) -> Known:
    try:
        found: shared.Json = json.loads((folder / "1-original" / "report" / "summary.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        found = {}
    brand, model = text_of(found, "identity", "brand"), text_of(found, "identity", "model")
    code_name = code or text_of(found, "identity", "code_name") or model
    return Known(part(maker or brand), part(code_name), brand, model, text_of(found, "identity", "board"), text_of(found, "chip", "evidence"), text_of(found, "android", "version"))


def names(folder: Path, one: Known, android: str, system: str, where: str) -> dict[str, shared.Json]:
    place = Path(where).expanduser() if where else folder / "3-work"
    kernel, device = f"android_kernel_{one.maker}_{one.code}", f"android_device_{one.maker}_{one.code}"
    return {
        "kernel": {"name": kernel, "folder": str(place / kernel), "default_branch": f"android-{android}"},
        "device": {"name": device, "folder": str(place / device), "default_branch": system},
        "topics": list(dict.fromkeys(word for word in (TOPIC, one.maker, one.code, part(one.chip), part(system.split("-")[0]), "android", "custom-rom") if word)),
        "search": f"https://api.github.com/search/repositories?q=topic:{TOPIC}+{one.code}",
    }


def skill_version() -> str:
    match = re.search(r'^\s+version:\s*"?([^"\n]+)"?', SKILL.read_text(encoding="utf-8"), flags=re.MULTILINE)
    return match.group(1) if match else "unknown"


def card(one: Known, args: argparse.Namespace) -> dict[str, shared.Json]:
    return {
        "format": 1,
        "made_with": TOPIC,
        "skill_version": skill_version(),
        "device": {"brand": one.brand, "model": one.model, "code_name": one.code, "board": one.board, "chip": one.chip, "came_with_android": one.android, "also_sold_as": []},
        "system": args.system,
        "android": args.android,
        "kernel": {"repository": args.kernel_repo, "commit": args.kernel_commit, "branch": f"android-{args.android}"},
        "sibling": args.sibling,
        "state": args.state,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Name the two repositories of a port, and write the card that lets others find them.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, about in (("names", "print names, places and branches; changes nothing"), ("card", "write REPO/revival.json")):
        command = commands.add_parser(name, help=about)
        command.add_argument("folder", metavar="DEVICE_FOLDER")
        if name == "card":
            command.add_argument("repo", metavar="REPO")
            command.add_argument("--state", required=True, choices=STATES)
            command.add_argument("--kernel-repo", default="", metavar="URL")
            command.add_argument("--kernel-commit", default="", metavar="HASH")
            command.add_argument("--sibling", default="", metavar="TEXT", help="the device the port started from")
        else:
            command.add_argument("--where", default="", metavar="FOLDER", help="where the person keeps repositories")
            command.add_argument("--json", action="store_true", help="print JSON")
        command.add_argument("--android", required=True, metavar="VERSION", help="the new Android version, such as 11")
        command.add_argument("--system", required=True, metavar="NAME", help="the system and its version, such as lineage-18.1")
        command.add_argument("--maker", default="", help="the maker, when the report's name isn't the usual one")
        command.add_argument("--code", default="", help="the code name, when the report's isn't the usual one")
    args = parser.parse_args()
    if not re.fullmatch(r"\d+(\.\d+)*", args.android) or not re.fullmatch(r"[a-z][a-z0-9]*(-[a-z0-9.]+)*", args.system):
        parser.error("--android takes a number such as 8.1, --system a lower-case name such as lineage-15.1")
    one = known(Path(args.folder), args.maker, args.code)
    if not one.maker or not one.code:
        print("The report doesn't name a maker and a code name. Give them with --maker and --code.", file=sys.stderr)
        return 1
    if args.command == "card":
        repo = Path(args.repo)
        if not repo.is_dir():
            parser.error(f"{repo} isn't a folder")
        (repo / "revival.json").write_text(json.dumps(card(one, args), indent=2) + "\n", encoding="utf-8")
        print(f"Written to {repo / 'revival.json'}")
        return 0
    found = names(Path(args.folder), one, args.android, args.system, args.where)
    if args.json:
        print(json.dumps(found, indent=2))
        return 0
    for role in ("kernel", "device"):
        entry = found[role]
        if isinstance(entry, dict):
            print(f"{role:<8}{entry['name']}\n        folder {entry['folder']}\n        default branch {entry['default_branch']}")
    print(f"topics  {' '.join(map(str, found['topics'])) if isinstance(found['topics'], list) else ''}\nsearch  {found['search']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
