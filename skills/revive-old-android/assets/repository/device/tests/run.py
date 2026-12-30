#!/usr/bin/env python3
"""Every test of this repository, from one place.

  run.py                  all that needs no device: sources, links, front page, and tests/simulated
  run.py device [WORD...] the parts of the connected device, or only checks with these words in their name

Exit code: 0 all passed; 1 something failed.
"""
from __future__ import annotations

import ast
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LINK = re.compile(r"\]\((?!https?:|mailto:|#|(?:\.\./){3})([^)#\s]+)")


def files() -> list[Path]:
    """What git knows; without git, every file outside local/."""
    listed = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT, check=False, capture_output=True, text=True)
    if listed.returncode == 0:
        return [ROOT / name for name in listed.stdout.split("\0") if name and (ROOT / name).is_file()]
    return [path for path in ROOT.rglob("*") if path.is_file() and path.relative_to(ROOT).parts[0] not in (".git", "local")]


def problem_in(path: Path) -> str:
    try:
        if path.suffix == ".py":
            ast.parse(path.read_text(encoding="utf-8"))
        elif path.suffix == ".json":
            json.loads(path.read_text(encoding="utf-8"))
        elif path.suffix == ".sh":
            return subprocess.run(["sh", "-n", str(path)], check=False, capture_output=True, text=True).stderr.strip()
        elif path.suffix == ".md":
            gone = [link for link in LINK.findall(path.read_text(encoding="utf-8")) if not (path.parent / link).exists()]
            return "links to nothing: " + ", ".join(gone) if gone else ""
    except (SyntaxError, ValueError) as error:
        return str(error)
    return ""


def front_page() -> str:
    first = (ROOT / "README.md").read_text(encoding="utf-8").strip().splitlines()[:12]
    return "" if any("revive-old-android" in line for line in first) else "the skill this was made with isn't named at the top of README.md"


def main(args: list[str]) -> int:
    if args[:1] == ["device"]:
        return subprocess.run([sys.executable, "-B", str(HERE / "device" / "check.py"), *args[1:]], check=False).returncode
    if args:
        print(__doc__)
        return 1
    found = {str(path.relative_to(ROOT)): problem_in(path) for path in files()}
    problems = [f"{name}: {problem}" for name, problem in found.items() if problem] + ([front_page()] if front_page() else [])
    print("\n".join(f"FAIL  {one}" for one in problems) or f"PASS  {len(found)} files can be read, and the front page is complete")
    open_points = sum(path.read_text(encoding="utf-8").count("TODO:") for path in files() if path.suffix == ".md")
    if open_points:
        print(f"NOTE  {open_points} places in the documents still say TODO")
    if not list((HERE / "simulated").glob("test_*.py")):
        print("SKIP  tests/simulated has no test yet: begin with the scripts in install/")
        return 1 if problems else 0
    tested = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", str(HERE / "simulated")], cwd=ROOT, check=False).returncode
    return 1 if problems or tested else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
