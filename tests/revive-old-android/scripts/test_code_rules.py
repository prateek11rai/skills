"""Rules for this skill's scripts: standard library, typed, no shell, no network, reading commands only."""
from __future__ import annotations

import ast
import re
import sys
import unittest
from pathlib import Path

import helpers

SKILL = helpers.SKILL
SHORTCUTS = ("An" + "y", "cast" + "(", "type" + ": ignore")


def python_files() -> list[Path]:
    return sorted((SKILL / "scripts").glob("*.py")) + sorted((SKILL / "assets").rglob("*.py")) + sorted(helpers.SIMULATION.glob("*.py")) + sorted((helpers.ROOT / "tests").rglob("*.py"))


class Code(unittest.TestCase):
    def test_every_script_explains_itself(self) -> None:
        for script in (SKILL / "scripts").glob("[a-z]*.py"):
            done = helpers.run_script(script.name, "--help")
            self.assertEqual(done.returncode, 0, script.name)
            documented = ast.get_docstring(ast.parse(script.read_text())) or ""
            for word in ("Usage:", "Exit code"):
                self.assertIn(word, documented, f"{script.name} says how it is called and what its exit codes mean")

    def test_standard_library_only(self) -> None:
        known = getattr(sys, "stdlib_module_names", None)
        if known is None:
            self.skipTest("this Python can't list its standard library")
        for script in (SKILL / "scripts").glob("*.py"):
            for node in ast.walk(ast.parse(script.read_text())):
                names = [alias.name for alias in node.names] if isinstance(node, ast.Import) else [node.module or ""] if isinstance(node, ast.ImportFrom) else []
                for name in names:
                    self.assertIn(name.split(".")[0], {*known, "_shared", "_private", "simulate"}, f"{script.name} imports {name}")

    def test_typed_and_flat(self) -> None:
        for path in python_files():
            text = path.read_text()
            for shortcut in SHORTCUTS:
                self.assertFalse(shortcut in text, f"{path.name}: exact types, no {shortcut}")
            for outer in ast.walk(ast.parse(text)):
                self.assertNotIsInstance(outer, ast.Lambda, f"{path.name}: line {getattr(outer, 'lineno', 0)}: a named function instead")
                if isinstance(outer, ast.FunctionDef):
                    inner = [node.name for node in ast.walk(outer) if node is not outer and isinstance(node, ast.FunctionDef)]
                    self.assertEqual(inner, [], f"{path.name}: no function inside {outer.name}")
                    self.assertIsNotNone(outer.returns, f"{path.name}: {outer.name} names what it returns")
                    for argument in outer.args.args + outer.args.kwonlyargs:
                        self.assertTrue(argument.annotation or argument.arg == "self", f"{path.name}: {outer.name}({argument.arg}) has a type")

    def test_scripts_never_use_a_shell(self) -> None:
        for script in (SKILL / "scripts").glob("*.py"):
            text = script.read_text()
            for risky in ("shell=True", "os.system", "eval(", "exec(", "verify=False", "_create_unverified_context"):
                self.assertNotIn(risky, text, script.name)

    def test_no_script_uses_the_network(self) -> None:
        for script in (SKILL / "scripts").glob("*.py"):
            for word in ("urllib", "http.client", "requests", "import ftplib", "create_connection", "curl"):
                self.assertNotIn(word, script.read_text(), script.name)

    def test_adb_is_only_fetched_from_google(self) -> None:
        text = (SKILL / "references/start/computer-setup.md").read_text()
        self.assertEqual({link.split("/")[2] for link in re.findall(r"https://[^\s`)|]+\.zip", text)}, {"dl.google.com"})
        self.assertIn("winget install -e --id Google.PlatformTools", text)

    def test_reading_scripts_send_no_changing_command(self) -> None:
        """doctor.py and read_device.py only read. Every device command starts with a program from a short list."""
        reading = re.compile(r"^(cat|ls|df|id|uname -m|getprop|getenforce|dumpsys \w+|wm (size|density)|pm list \w+|echo)( |$)")
        sys.path.insert(0, str(helpers.SCRIPTS))
        import read_device

        for name, command in read_device.READS:
            steps = [step.strip() for step in re.sub(r"^for \w+ in \S+; do | done$|\$\((cat [^)]*)\)", "", command.replace("2>/dev/null", "")).split(";") if step.strip()]
            for step in steps:
                self.assertRegex(step, reading, f"{name}: {command}")
            self.assertNotIn(">", command.replace("2>/dev/null", ""), f"{name} writes to a file: {command}")
        used: set[str] = set()
        for script in ("doctor.py", "read_device.py", "_shared.py"):
            used.update(re.findall(r'\[(?:adb|fastboot)(?:\.path)?, (?:"-s", \w+, )?"([\w-]+)"', (SKILL / "scripts" / script).read_text()))
        self.assertEqual(used, {"devices", "shell", "pull"}, "the only adb and fastboot commands the reading scripts send")


if __name__ == "__main__":
    unittest.main()
