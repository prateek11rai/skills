"""The skill folder against the Agent Skills format, the registry scan's known findings, and this repo's code rules."""
from __future__ import annotations

import ast
import json
import re
import sys
import unittest
from pathlib import Path

import helpers

SKILL = helpers.SKILL
FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
# Files the skill tells the agent to create in the device folder; they are not files of the skill.
MADE_LATER = {"status.md", "log.md", "sources.md", "hardware.md", "summary.md", "README.md", "SKILL.md", "problem-report.md"}
SHORTCUTS = ("An" + "y", "cast" + "(", "type" + ": ignore")


def frontmatter() -> dict[str, str]:
    """The top-level fields of SKILL.md; folded and nested values as one text each."""
    block = (SKILL / "SKILL.md").read_text().split("---\n")[1]
    fields: dict[str, str] = {}
    key = ""
    for line in block.splitlines():
        top = re.match(r"^([a-z-]+):\s*(.*)$", line)
        if top:
            key = top.group(1)
            fields[key] = "" if top.group(2) in (">-", ">", "|") else top.group(2).strip('"')
        elif key and line.strip():
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields


def documents() -> list[Path]:
    return [SKILL / "SKILL.md", *sorted((SKILL / "references").glob("*.md"))]


def code_blocks(text: str) -> list[tuple[str, list[str]]]:
    found = re.findall(r"^```(\w*)\n(.*?)^```", text, flags=re.MULTILINE | re.DOTALL)
    return [(language, [line for line in body.splitlines() if line.strip()]) for language, body in found]


def python_files() -> list[Path]:
    return sorted((SKILL / "scripts").glob("*.py")) + sorted(helpers.SIMULATION.glob("*.py")) + sorted(helpers.HERE.glob("*.py"))


class Format(unittest.TestCase):
    def test_frontmatter(self) -> None:
        fields = frontmatter()
        self.assertLessEqual(set(fields), FIELDS, "only the six fields of the format")
        name = fields["name"]
        self.assertEqual(name, SKILL.name, "the name equals the folder name")
        self.assertRegex(name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(name), 64)
        self.assertFalse(any(word in name for word in ("anthropic", "claude")))
        self.assertTrue(0 < len(fields["description"]) <= 1024, len(fields["description"]))
        self.assertIn("Use this skill", fields["description"], "the description says when to use it")
        self.assertLessEqual(len(fields["compatibility"]), 500)
        self.assertRegex(fields["metadata"], r'^version: "\d+\.\d+\.\d+"$')

    def test_skill_file_stays_small(self) -> None:
        text = (SKILL / "SKILL.md").read_text()
        self.assertLess(len(text.splitlines()), 500)
        self.assertLess(len(text.split()) * 1.4, 5000, "about 5,000 tokens at most")

    def test_every_named_file_exists(self) -> None:
        for document in documents():
            text = document.read_text()
            for path in set(re.findall(r"\b((?:references|scripts|assets|evals)/[\w.-]+\.\w+)", text)):
                self.assertTrue((SKILL / path).is_file(), f"{document.name} names {path}")
            for name in set(re.findall(r"`([a-z-]+\.md)`", text)) - MADE_LATER:
                self.assertTrue((SKILL / "references" / name).is_file(), f"{document.name} names {name}")
            for name in set(re.findall(r"`(\w+\.py)`", text)):
                self.assertTrue((SKILL / "scripts" / name).is_file(), f"{document.name} names {name}")

    def test_references_are_one_step_from_the_skill_file(self) -> None:
        text = (SKILL / "SKILL.md").read_text()
        for reference in (SKILL / "references").glob("*.md"):
            self.assertIn(f"references/{reference.name}", text, "every reference is named in SKILL.md with when to read it")
            lines = reference.read_text().splitlines()
            if len(lines) > 100:
                self.assertGreaterEqual(sum(line.startswith("- [") for line in lines[:20]), 3, f"{reference.name} is long and needs a list of contents at the top")

    def test_scripts_table_is_complete(self) -> None:
        text = (SKILL / "SKILL.md").read_text()
        for script in (SKILL / "scripts").glob("[a-z]*.py"):
            self.assertIn(f"| `{script.name}` |", text)

    def test_no_leftovers(self) -> None:
        unwanted = [path for path in SKILL.rglob("*") if path.name in ("__pycache__", ".DS_Store") or path.suffix in (".pyc", ".part", ".zip", ".img")]
        self.assertEqual(unwanted, [])
        self.assertEqual({path.name for path in SKILL.iterdir()}, {"SKILL.md", "README.md", "LICENSE", "references", "scripts", "assets", "evals"})

    def test_docs_pass_the_registry_scan_rules(self) -> None:
        for document in documents():
            text = document.read_text()
            self.assertNotIn("access token", text.lower(), document.name)
            for language, lines in code_blocks(text):
                if language in ("sh", "bash", "shell", "powershell"):
                    self.assertEqual(len(lines), 1, f"{document.name}: one command in each block: {lines}")
                    self.assertFalse(re.search(r"&&|;|\$\(|<\(", lines[0]), f"{document.name}: {lines[0]}")

    def test_nothing_private(self) -> None:
        for path in SKILL.rglob("*"):
            if path.is_file():
                text = path.read_text(errors="replace")
                public = re.sub(r"prateek11rai/(android_|skills\b)|\(c\) 2026 prateek11rai", "", text)  # published repositories and the licence
                for pattern in (r"/Users/\w", r"/home/[a-z]+/", r"[\w.]+@[\w-]+\.(com|org|net)\b", r"(?i)prateek"):
                    self.assertFalse(re.search(pattern, public), f"{pattern} in {path.name}")

    def test_licence_and_readme(self) -> None:
        self.assertEqual(frontmatter()["license"], "MIT")
        self.assertTrue((SKILL / "LICENSE").read_text().startswith("MIT License"))
        self.assertIn("npx skills add prateek11rai/skills --skill revive-old-android", (SKILL / "README.md").read_text())

    def test_trigger_queries(self) -> None:
        queries = json.loads((helpers.HERE / "trigger-queries.json").read_text())
        self.assertGreaterEqual(sum(query["should_trigger"] for query in queries), 8)
        self.assertGreaterEqual(sum(not query["should_trigger"] for query in queries), 8)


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
        text = (SKILL / "references/computer-setup.md").read_text()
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
