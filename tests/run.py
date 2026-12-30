#!/usr/bin/env python3
"""Run the tests of every skill, or of one, all test classes at the same time.

Usage:
  python3 -B tests/run.py [SKILL ...]
  python3 -B tests/run.py --only test_doctor
  python3 -B tests/run.py --only test_doctor.States.test_ready

tests/every_skill/ holds for each skill and always runs. tests/SKILL/ holds what only that skill needs.

Exit code: 0 all passed; 1 something failed; 2 nothing to run.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
CLASS = re.compile(r"^class (\w+)\(.*(?:TestCase|Scratch)\):", flags=re.MULTILINE)


class Part(NamedTuple):
    folder: Path
    name: str  # what unittest is asked for: module.Class or module.Class.test


def parts(skills: list[str], only: str) -> list[Part]:
    folders = [HERE / "every_skill", *(HERE / skill for skill in skills)]
    files = sorted(path for folder in folders for path in folder.rglob("test_*.py"))
    if only:
        return [Part(path.parent, only) for path in files if path.stem == only.split(".")[0]]
    return [Part(path.parent, f"{path.stem}.{name}") for path in files for name in CLASS.findall(path.read_text(encoding="utf-8")) if name != "Scratch"]


def begin(part: Part) -> subprocess.Popen[str]:
    skill = part.folder.relative_to(HERE).parts[0]
    env = {**os.environ, "PYTHONPATH": str(HERE / skill / "support")}
    return subprocess.Popen([sys.executable, "-B", "-m", "unittest", part.name], cwd=part.folder, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the tests of every skill, or of one.")
    known = sorted(path.name for path in HERE.iterdir() if path.is_dir() and path.name not in ("every_skill", "__pycache__"))
    parser.add_argument("skills", metavar="SKILL", nargs="*", help=f"one of: {', '.join(known)}")
    parser.add_argument("--only", metavar="NAME", default="", help="one test file, class or test")
    args = parser.parse_args()
    if unknown := set(args.skills) - set(known):
        parser.error(f"no tests for {', '.join(sorted(unknown))}")
    began = time.monotonic()
    running = {part: begin(part) for part in parts(args.skills or known, args.only)}
    if not running:
        print("No such test.")
        return 2
    failed = 0
    for part, process in running.items():
        said = process.communicate()[0].strip().splitlines()
        failed += process.returncode != 0
        print(f"{part.folder.relative_to(HERE)}/{part.name}: {' '.join(said[-3:]) if process.returncode == 0 else chr(10).join(said[-40:])}")
    print(f"{len(running) - failed} of {len(running)} test classes passed in {time.monotonic() - began:.0f} s")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
