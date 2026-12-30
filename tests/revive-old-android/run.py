#!/usr/bin/env python3
"""Run every test class at the same time.

Usage:
  python3 -B tests/revive-old-android/run.py

Exit code: 0 all passed; 1 something failed.
"""
from __future__ import annotations

import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    began = time.monotonic()
    modules = [f"{path.stem}.{name}" for path in sorted(HERE.glob("test_*.py")) for name in re.findall(r"^class (\w+)\(.*(?:TestCase|Scratch)\):", path.read_text(encoding="utf-8"), flags=re.MULTILINE) if name != "Scratch"]
    running = {name: subprocess.Popen([sys.executable, "-B", "-m", "unittest", name], cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for name in modules}
    failed = 0
    for name, process in running.items():
        said = process.communicate()[0].strip().splitlines()
        failed += process.returncode != 0
        print(f"{name}: {' '.join(said[-3:]) if process.returncode == 0 else chr(10).join(said[-40:])}")
    print(f"{len(modules) - failed} of {len(modules)} test classes passed in {time.monotonic() - began:.0f} s")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
