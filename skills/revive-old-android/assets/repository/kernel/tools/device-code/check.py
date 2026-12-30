#!/usr/bin/env python3
"""Compare the values in this kernel's source with those of the device's original kernel.

  check.py            every row of values.json; README.md says what a row holds

Exit code: 0 all equal, or different on purpose; 1 a difference, a value that wasn't found, or no rows yet.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def compare(row: dict[str, str]) -> tuple[bool, str]:
    source = ROOT / row["file"]
    match = re.search(row["find"], source.read_text(encoding="utf-8", errors="replace")) if source.is_file() else None
    if not match:
        return False, f"not found in {row['file']}"
    value = match.group(1)
    if value == row["original"]:
        return True, f"{value}, as in the original"
    if value == row.get("ours") and row.get("because"):
        return True, f"{value} on purpose, the original has {row['original']}: {row['because']}"
    return False, f"{value}, but the original has {row['original']}"


def main() -> int:
    rows = json.loads((HERE / "values.json").read_text(encoding="utf-8"))
    if not rows:
        print("FAIL  values.json is empty. Begin with the battery: highest voltage, charging currents.")
        return 1
    results = [(row["what"], *compare(row)) for row in rows]
    for what, good, said in results:
        print(f"{'PASS' if good else 'FAIL'}  {what}: {said}")
    return 0 if all(good for _what, good, _said in results) else 1


if __name__ == "__main__":
    sys.exit(main())
