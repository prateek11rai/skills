#!/usr/bin/env python3
"""Write a problem report about this skill, without private values, for the person to read first.

Usage:
  python3 scripts/problem_report.py DEVICE_FOLDER --stage STAGE --happened TEXT --expected TEXT
                                    [--output FILE_WITH_COMMAND_OUTPUT] [--agent NAME]

It collects the skill's version, the computer's system, the device's model, chip and Android from the
report, and the last lines of log.md. The device's own numbers, addresses, names and home folders are
taken out. The text goes to DEVICE_FOLDER/3-work/problem-report.md.

It sends nothing. Show the person the text; references/finish/repositories.md says how to file it.

Exit code: 0 written; 1 a private value was still in it, nothing written; 2 wrong arguments.
"""
from __future__ import annotations

import argparse
import json
import platform
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no build leftovers in the skill folder
import _private as private  # noqa: E402
import _shared as shared  # noqa: E402

SKILL = Path(__file__).resolve().parent.parent / "SKILL.md"
LOG_LINES, OUTPUT_LINES = 25, 80


def skill_version() -> str:
    match = re.search(r'^\s+version:\s*"?([^"\n]+)"?', SKILL.read_text(encoding="utf-8"), flags=re.MULTILINE)
    return match.group(1) if match else "unknown"


def device_lines(folder: Path) -> list[str]:
    try:
        found = json.loads((folder / "1-original" / "report" / "summary.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ["- Device: not read yet"]
    wanted = (("Maker", "identity", "brand"), ("Model", "identity", "model"), ("Code name", "identity", "code_name"), ("Chip", "chip", "evidence"), ("Android", "android", "version"), ("Kernel", "kernel", "version"), ("Bootloader", "lock", "state"))
    parts = [(title, found.get(part), key) for title, part, key in wanted]
    return [f"- {title}: {part[key]}" for title, part, key in parts if isinstance(part, dict) and part.get(key)]


def tail(path: Path, count: int) -> str:
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").rstrip().splitlines()
    except OSError:
        return "(none)"
    return "\n".join(lines[-count:]) or "(none)"


def build(folder: Path, args: argparse.Namespace) -> str:
    fence = "`" * 4
    parts = [
        "## What happened\n\n" + args.happened,
        "## What should have happened\n\n" + args.expected,
        "## Where\n\n" + "\n".join([f"- Stage: {args.stage}", f"- Skill version: {skill_version()}", f"- Computer: {shared.system_name()} {platform.release()} ({platform.machine()}), Python {platform.python_version()}", f"- Agent: {args.agent}", *device_lines(folder)]),
        f"## Last steps\n\n{fence}text\n{tail(folder / 'log.md', LOG_LINES)}\n{fence}",
    ]
    if args.output:
        parts.append(f"## Output\n\n{fence}text\n{tail(Path(args.output), OUTPUT_LINES)}\n{fence}")
    return "\n\n".join(parts) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Write a problem report about this skill, without private values, for the person to read first.")
    parser.add_argument("device_folder")
    parser.add_argument("--stage", required=True, help="the stage of the path, such as Backup")
    parser.add_argument("--happened", required=True, help="what went wrong, in a few sentences")
    parser.add_argument("--expected", required=True, help="what the skill should have done or known")
    parser.add_argument("--output", metavar="FILE", help="a file with the output of the command that failed")
    parser.add_argument("--agent", default="not said", help="the agent and model in use")
    args = parser.parse_args()
    folder = Path(args.device_folder)
    if not (folder / "log.md").is_file():
        parser.error(f"{folder} isn't a device folder")
    known = private.secrets(folder)
    text = private.redact(build(folder, args), known)
    left = private.kinds_in(text, known, [])
    if left:
        print("Not written. Still in the text: " + ", ".join(left), file=sys.stderr)
        return 1
    target = folder / "3-work" / "problem-report.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    print(f"Written to {target}. Nothing was sent. Show the person the text and ask before filing it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
