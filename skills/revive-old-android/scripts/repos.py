#!/usr/bin/env python3
"""Name the two repositories of a port, start them, and check that they are complete.

Usage:
  python3 scripts/repos.py names DEVICE_FOLDER --android 8.1 --system lineage-15.1 [--where FOLDER]
                                 [--maker MAKER] [--code CODENAME] [--json]
  python3 scripts/repos.py card DEVICE_FOLDER REPO --android 8.1 --system lineage-15.1
                                --state STATE [--kernel-repo URL] [--kernel-commit HASH] [--sibling TEXT]
                                [--maker MAKER] [--code CODENAME]
  python3 scripts/repos.py start DEVICE_FOLDER REPO --role device|kernel --android 8.1 --system lineage-15.1
                                 [--maker MAKER] [--code CODENAME]
  python3 scripts/repos.py check REPO

names   prints the names, places and default branches of the kernel and the device repository.
        Changes nothing. They go into DEVICE_FOLDER/3-work unless --where names another folder.
card    writes REPO/revival.json: which device, which system, which kernel, how far it works. It holds
        nothing that belongs to this one device or its owner.
start   puts the starter files into REPO: a front page that names this skill first, the guide for agents,
        the documents and a test bed. A file that is there already is never changed.
check   says what REPO still lacks before others see it. Changes nothing.

STATE is one of: started, boots, partly, works.

Exit code: 0 done; 1 the device isn't known well enough, or check found something; 2 wrong arguments.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path
from typing import NamedTuple

sys.dont_write_bytecode = True  # no build leftovers in the skill folder
import _shared as shared  # noqa: E402

TOPIC = "revive-old-android"
STATES = ("started", "boots", "partly", "works")
HOME = Path(__file__).resolve().parent.parent
SKILL = HOME / "SKILL.md"
STARTERS = HOME / "assets" / "repository"
SKILL_URL = "https://github.com/prateek11rai/skills/tree/main/skills/revive-old-android"
INSTALL = "npx skills add prateek11rai/skills --skill revive-old-android"
# Stored under other names, so that nothing takes the starters for this skill's own files.
RENAMED = {"agent-guide.md": "AGENTS.md", "gitignore": ".gitignore", "LICENSE.txt": "LICENSE", "github": ".github"}
NEEDED = {
    "device": ("README.md", "AGENTS.md", "LICENSE", "revival.json", "docs/status.md", "docs/hardware.md", "docs/how-it-is-made.md", "docs/installing.md", "tests/run.py"),
    "kernel": (".github/README.md", "AGENTS.md"),
}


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


def person_name(one: Known) -> str:
    return one.model if not one.brand or one.model.lower().startswith(one.brand.lower() + " ") else f"{one.brand} {one.model}"


def start(one: Known, repo: Path, role: str, android: str, system: str) -> tuple[list[str], list[str]]:
    """Copy the starters. Returns what was written and what was there already."""
    fill = {
        "DEVICE": person_name(one) or one.code, "CODE": one.code, "BOARD": one.board or "TODO: board name", "CHIP": one.chip or "TODO: chip", "CAME_WITH": one.android or "TODO: version",
        "ANDROID": android, "SYSTEM": system, "SKILL_URL": SKILL_URL, "SKILL_INSTALL": INSTALL, "YEAR": time.strftime("%Y"), "DATE": time.strftime("%Y-%m-%d"),
        "KERNEL_REPO": f"android_kernel_{one.maker}_{one.code}", "DEVICE_REPO": f"android_device_{one.maker}_{one.code}",
    }
    sources = {path.relative_to(STARTERS / role): path for path in sorted((STARTERS / role).rglob("*")) if path.is_file() and path.suffix != ".pyc"}
    if role == "device":
        sources[Path("docs/status.md")] = HOME / "assets" / "status.md"
    written: list[str] = []
    kept: list[str] = []
    for name, source in sources.items():
        target = Path(*(RENAMED.get(piece, one.code if piece == "device-code" else piece) for piece in name.parts))
        if (repo / target).exists():
            kept.append(target.as_posix())
            continue
        text = source.read_text(encoding="utf-8")
        for word, value in fill.items():
            text = text.replace("{{" + word + "}}", value)
        (repo / target).parent.mkdir(parents=True, exist_ok=True)
        (repo / target).write_text(text, encoding="utf-8")
        written.append(target.as_posix())
    return written, kept


def role_of(repo: Path) -> str:
    return "kernel" if (repo / "Kconfig").is_file() or "android_kernel" in repo.name else "device"


def lacking(repo: Path) -> list[str]:
    """What a stranger who finds this repository would miss."""
    role = role_of(repo)
    found = [f"{name} is missing" for name in NEEDED[role] if not (repo / name).is_file()]
    front = repo / NEEDED[role][0]
    if front.is_file():
        first = "\n".join(front.read_text(encoding="utf-8").strip().splitlines()[:12])
        if SKILL_URL not in first:
            found.append(f"{NEEDED[role][0]} doesn't name the skill at its top. Its first line should be: {credit()}")
    if role == "device" and not (list((repo / "tests").rglob("check*.py")) or list((repo / "tests").rglob("test_*.py"))):
        found.append("tests/ holds no test")
    if role == "kernel" and not list((repo / "tools").glob("*/check*")):
        found.append("tools/ holds no check of this device's values")
    own = [path for path in (repo.rglob("*.md") if role == "device" else [*repo.glob("AGENTS.md"), *(repo / ".github").rglob("*.md"), *(repo / "tools").glob("*/README.md")]) if ".git" not in path.relative_to(repo).parts]
    for path in sorted(own):
        text = path.read_text(encoding="utf-8", errors="replace")
        open_points = text.count("TODO:") + len(re.findall(r"\{\{[A-Z_]+\}\}", text)) + text.count("| TODO |")
        if open_points:
            found.append(f"{path.relative_to(repo).as_posix()} has {open_points} open places (TODO)")
    return found


def credit() -> str:
    front = (STARTERS / "device" / "README.md").read_text(encoding="utf-8").splitlines()[0]
    return front.replace("{{SKILL_URL}}", SKILL_URL).replace("{{SKILL_INSTALL}}", INSTALL)


def main() -> int:
    parser = argparse.ArgumentParser(description="Name the two repositories of a port, start them, and check that they are complete.")
    commands = parser.add_subparsers(dest="command", required=True)
    checking = commands.add_parser("check", help="say what a repository still lacks; changes nothing")
    checking.add_argument("repo", metavar="REPO")
    for name, about in (("names", "print names, places and branches; changes nothing"), ("card", "write REPO/revival.json"), ("start", "put the starter files into REPO")):
        command = commands.add_parser(name, help=about)
        command.add_argument("folder", metavar="DEVICE_FOLDER")
        if name != "names":
            command.add_argument("repo", metavar="REPO")
        if name == "start":
            command.add_argument("--role", required=True, choices=sorted(NEEDED))
        elif name == "card":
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
    if args.command != "names" and not Path(args.repo).is_dir():
        parser.error(f"{args.repo} isn't a folder")
    if args.command == "check":
        problems = lacking(Path(args.repo).resolve())
        print("\n".join(f"LACKS  {one}" for one in problems) or "Complete: the skill is named at the top, and nothing is left open.")
        return 1 if problems else 0
    if not re.fullmatch(r"\d+(\.\d+)*", args.android) or not re.fullmatch(r"[a-z][a-z0-9]*(-[a-z0-9.]+)*", args.system):
        parser.error("--android takes a number such as 8.1, --system a lower-case name such as lineage-15.1")
    one = known(Path(args.folder), args.maker, args.code)
    if not one.maker or not one.code:
        print("The report doesn't name a maker and a code name. Give them with --maker and --code.", file=sys.stderr)
        return 1
    if args.command == "card":
        repo = Path(args.repo)
        (repo / "revival.json").write_text(json.dumps(card(one, args), indent=2) + "\n", encoding="utf-8")
        print(f"Written to {repo / 'revival.json'}")
        return 0
    if args.command == "start":
        written, kept = start(one, Path(args.repo), args.role, args.android, args.system)
        print("\n".join([*(f"new   {name}" for name in written), *(f"kept  {name}" for name in kept)]))
        if NEEDED[args.role][0] in kept:
            print(f"\n{NEEDED[args.role][0]} was there already. Put this line at its top:\n{credit()}")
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
