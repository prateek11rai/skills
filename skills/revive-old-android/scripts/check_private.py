#!/usr/bin/env python3
"""Look for private things in a repository or a folder before it is made public.

Usage:
  python3 scripts/check_private.py DEVICE_FOLDER PATH... [--base REF] [--allow TEXT] [--json]

It learns the device's own numbers (serial, IMEI, hardware addresses) from the report in DEVICE_FOLDER
and this computer's names, then searches every file under each PATH. For a git repository it also
searches every commit: messages, authors and changes. It adds general patterns such as private keys.

--base REF    leave out the commits that REF already has. Use it for a fork, with the original
              project's branch, so that only your own commits are searched.
--allow TEXT  a value that may be public, such as the address the person signs commits with.

Findings name the kind and the place, never the value. Changes nothing, sends nothing.
It can't read pictures: look at each one yourself.

Exit code: 0 nothing found; 1 something found; 2 wrong arguments.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

sys.dont_write_bytecode = True  # no build leftovers in the skill folder
import _private as private  # noqa: E402
import _shared as shared  # noqa: E402

PICTURES = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4")


class Finding(NamedTuple):
    where: str
    kind: str


def files_of(path: Path) -> Iterator[Path]:
    if path.is_file():
        yield path
        return
    for one in sorted(path.rglob("*")):
        if one.is_file() and not one.is_symlink() and ".git" not in one.relative_to(path).parts:
            yield one


def search_files(path: Path, known: list[private.Secret], allowed: list[str]) -> tuple[list[Finding], list[str]]:
    found: list[Finding] = []
    pictures: list[str] = []
    for one in files_of(path):
        if one.suffix.lower() in PICTURES:
            pictures.append(str(one))
        data = one.read_bytes()
        binary = b"\0" in data[:8000]
        text = data.decode("latin-1" if binary else "utf-8", errors="replace")
        kinds = [secret.kind for secret in known if secret.value.lower() in text.lower() and secret.value not in allowed] if binary else private.kinds_in(text, known, allowed)
        found += [Finding(str(one), kind) for kind in dict.fromkeys(kinds)]
    return found, pictures


def search_history(repo: Path, base: str, known: list[private.Secret], allowed: list[str]) -> list[Finding]:
    command = ["git", "-C", str(repo), "log", "--all", "-p", "--text", "--no-color", "--format=commit %H%nAuthor %an <%ae>%nCommitter %cn <%ce>%n%B"]
    found: dict[Finding, None] = {}
    commit = ""
    with subprocess.Popen(command + (["--not", base] if base else []), stdout=subprocess.PIPE, stderr=subprocess.PIPE) as running:
        for line in running.stdout or ():
            text = line.decode("utf-8", errors="replace")
            if text.startswith("commit ") and len(text.split()) == 2:
                commit = text.split()[1][:12]
            for kind in private.kinds_in(text, known, allowed):
                found[Finding(f"commit {commit}", kind)] = None
        problem = (running.stderr.read() if running.stderr else b"").decode("utf-8", errors="replace").strip()
    if running.returncode and "does not have any commits" not in problem:
        raise ValueError(f"git couldn't read the history of {repo}: {problem}")
    return list(found)


def main() -> int:
    parser = argparse.ArgumentParser(description="Look for private things in a repository or a folder before it is made public.")
    parser.add_argument("device_folder", help="the device's revival folder, whose report names the values to look for")
    parser.add_argument("paths", nargs="+", metavar="PATH", help="repositories, folders or files to search")
    parser.add_argument("--base", default="", metavar="REF", help="leave out commits that REF already has")
    parser.add_argument("--allow", action="append", default=[], metavar="TEXT", help="a value that may be public; can be repeated")
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args()
    folder = Path(args.device_folder)
    if not (folder / "log.md").is_file():
        parser.error(f"{folder} isn't a device folder")
    if args.base.startswith("-"):
        parser.error("--base must be a branch, tag or commit")
    known = private.secrets(folder)
    found: list[Finding] = []
    pictures: list[str] = []
    for path in [Path(one) for one in args.paths]:
        if not path.exists():
            parser.error(f"{path} isn't there")
        in_files, seen = search_files(path, known, args.allow)
        found, pictures = found + in_files, pictures + seen
        if (path / ".git").exists():
            try:
                found += search_history(path, args.base, known, args.allow)
            except (OSError, ValueError) as problem:
                parser.error(str(problem))
    learned = sum(1 for one in known if one.kind.startswith("the device's"))
    result: dict[str, shared.Json] = {
        "state": "found" if found else "clean",
        "device_values_known": learned,
        "findings": [{"where": one.where, "kind": one.kind} for one in found],
        "pictures_to_look_at": list(pictures),
    }
    if args.json:
        print(json.dumps(result, indent=2))
        return 1 if found else 0
    for one in found:
        print(f"FOUND  {one.kind}: {one.where}")
    for name in pictures:
        print(f"LOOK   {name}")
    if not learned:
        print("NOTE   The report gave no device numbers, so only general patterns were searched.")
    print(f"{len(found)} private things found, {len(pictures)} pictures to look at yourself.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
