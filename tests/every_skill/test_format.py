"""What holds for every skill of this repository: its format, its map, its links, and nothing private."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILLS = sorted(path.parent for path in (ROOT / "skills").glob("*/SKILL.md"))
FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
INSIDE = {"SKILL.md", "README.md", "LICENSE", "references", "scripts", "assets", "evals"}
PATH = re.compile(r"(?<![\w/.-])((?:references|scripts|assets|evals)/[\w./-]*\w\.\w+)")
LONGEST_PAGE = 200


def frontmatter(skill: Path) -> dict[str, str]:
    """The top-level fields of SKILL.md; folded and nested values as one text each."""
    fields: dict[str, str] = {}
    key = ""
    for line in (skill / "SKILL.md").read_text().split("---\n")[1].splitlines():
        top = re.match(r"^([a-z-]+):\s*(.*)$", line)
        if top:
            key = top.group(1)
            fields[key] = "" if top.group(2) in (">-", ">", "|") else top.group(2).strip('"')
        elif key and line.strip():
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields


def pages(skill: Path) -> list[Path]:
    """The reference pages, without the map."""
    return [path for path in sorted((skill / "references").rglob("*.md")) if path != skill / "references" / "README.md"]


def documents(skill: Path) -> list[Path]:
    return [skill / "SKILL.md", *sorted((skill / "references").rglob("*.md"))]


def code_blocks(text: str) -> list[tuple[str, list[str]]]:
    found = re.findall(r"^```(\w*)\n(.*?)^```", text, flags=re.MULTILINE | re.DOTALL)
    return [(language, [line for line in body.splitlines() if line.strip()]) for language, body in found]


class Format(unittest.TestCase):
    def test_there_are_skills(self) -> None:
        self.assertTrue(SKILLS)
        self.assertEqual({path.name for path in (ROOT / "skills").iterdir() if path.is_dir()}, {skill.name for skill in SKILLS}, "a folder without SKILL.md")

    def test_frontmatter(self) -> None:
        for skill in SKILLS:
            with self.subTest(skill.name):
                fields = frontmatter(skill)
                self.assertLessEqual(set(fields), FIELDS, "only the six fields of the format")
                name = fields["name"]
                self.assertEqual(name, skill.name, "the name equals the folder name")
                self.assertRegex(name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
                self.assertLessEqual(len(name), 64)
                self.assertFalse(any(word in name for word in ("anthropic", "claude")))
                self.assertTrue(0 < len(fields["description"]) <= 1024, len(fields["description"]))
                self.assertIn("Use this skill", fields["description"], "the description says when to use it")
                self.assertLessEqual(len(fields.get("compatibility", "")), 500)
                self.assertRegex(fields["metadata"], r'version: "\d+\.\d+\.\d+"')

    def test_the_first_page_stays_small(self) -> None:
        for skill in SKILLS:
            text = (skill / "SKILL.md").read_text()
            self.assertLess(len(text.splitlines()), 500, skill.name)
            self.assertLess(len(text.split()) * 1.4, 5000, f"{skill.name}: about 5,000 tokens at most")

    def test_only_what_belongs_there(self) -> None:
        for skill in SKILLS:
            self.assertLessEqual({path.name for path in skill.iterdir()}, INSIDE, skill.name)
            unwanted = [path for path in skill.rglob("*") if path.name in ("__pycache__", ".DS_Store") or path.suffix in (".pyc", ".part", ".zip", ".img", ".png", ".jpg", ".svg", ".gif")]
            self.assertEqual(unwanted, [], "every file here is installed on users' computers; pictures belong in docs/images/")

    def test_nothing_private(self) -> None:
        for path in (one for skill in SKILLS for one in skill.rglob("*") if one.is_file()):
            text = path.read_text(errors="replace")
            public = re.sub(r"prateek11rai/(android_|skills\b)|\(c\) 2026 prateek11rai|author: prateek11rai", "", text)
            for pattern in (r"/Users/\w", r"/home/[a-z]+/", r"[\w.]+@[\w-]+\.(com|org|net)\b", r"(?i)prateek"):
                self.assertFalse(re.search(pattern, public), f"{pattern} in {path.name}")

    def test_licence_and_readme(self) -> None:
        for skill in SKILLS:
            readme = (skill / "README.md").read_text()
            self.assertEqual(frontmatter(skill)["license"], "MIT")
            self.assertEqual((skill / "LICENSE").read_text(), (ROOT / "LICENSE").read_text(), skill.name)
            self.assertIn(f"npx skills add prateek11rai/skills --skill {skill.name}", readme)
            self.assertIn(f"skills/{skill.name}/", (ROOT / "README.md").read_text(), "the list in the main README")
            self.assertIn(f'src="../../docs/images/{skill.name}/banner.png"', readme, "the banner, as it was painted")
            for picture in re.findall(r'(?:src(?:set)?="|\]\()(\.\./[^")]+)', readme):
                self.assertTrue((skill / picture).resolve().is_file(), picture)

    def test_sentences_that_should_wake_it(self) -> None:
        for skill in SKILLS:
            queries = json.loads((ROOT / "tests" / skill.name / "evals" / "trigger-queries.json").read_text())
            self.assertGreaterEqual(sum(query["should_trigger"] for query in queries), 8, skill.name)
            self.assertGreaterEqual(sum(not query["should_trigger"] for query in queries), 8, skill.name)


class References(unittest.TestCase):
    def test_every_named_file_exists(self) -> None:
        for skill in SKILLS:
            for document in documents(skill):
                for path in set(PATH.findall(document.read_text())):
                    self.assertTrue((skill / path).is_file(), f"{document.relative_to(skill)} names {path}")

    def test_every_page_is_on_the_map_once(self) -> None:
        """references/README.md lists each page with when to read it, under the heading of its folder."""
        for skill in SKILLS:
            chart = (skill / "references" / "README.md").read_text()
            listed = re.findall(r"^\| `(references/[\w./-]+)` \| (.+) \|$", chart, flags=re.MULTILINE)
            self.assertEqual(sorted(path for path, _when in listed), [str(page.relative_to(skill)) for page in pages(skill)], skill.name)
            for path, when in listed:
                self.assertGreater(len(when.split()), 1, f"{path}: say when to read it")
                before = chart[: chart.index(f"| `{path}`")]
                self.assertEqual(re.findall(r"^## (\w+)", before, flags=re.MULTILINE)[-1], path.split("/")[1], f"{path} is under its folder's heading")

    def test_the_first_page_names_the_map_and_every_folder(self) -> None:
        for skill in SKILLS:
            text = (skill / "SKILL.md").read_text()
            self.assertIn("references/README.md", text)
            for folder in {page.relative_to(skill).parts[1] for page in pages(skill)}:
                self.assertIn(f"references/{folder}/", text, f"{skill.name}: no stage leads to {folder}")

    def test_pages_are_easy_to_take_in(self) -> None:
        for page in (one for skill in SKILLS for one in pages(skill)):
            lines = page.read_text().splitlines()
            self.assertLessEqual(len(lines), LONGEST_PAGE, f"{page.name}: split it by question")
            self.assertTrue(lines[0].startswith("# "), page.name)
            self.assertLessEqual(len(page.parts) - page.parts.index("references"), 4, f"{page}: folders in folders in folders")
            if len(lines) > 100:
                self.assertGreaterEqual(sum(line.startswith("- [") for line in lines[:20]), 3, f"{page.name} is long and needs a list of contents at the top")

    def test_contents_lead_somewhere(self) -> None:
        for page in (one for skill in SKILLS for one in pages(skill)):
            text = page.read_text()
            headings = {re.sub(r"[^\w -]", "", line.lstrip("#").strip().lower()).replace(" ", "-") for line in text.splitlines() if line.startswith("#")}
            for anchor in re.findall(r"\]\(#([^)]+)\)", text):
                self.assertIn(anchor, headings, page.name)

    def test_one_command_in_each_block(self) -> None:
        for document in (one for skill in SKILLS for one in documents(skill)):
            for language, lines in code_blocks(document.read_text()):
                if language in ("sh", "bash", "shell", "powershell"):
                    self.assertEqual(len(lines), 1, f"{document.name}: one command in each block: {lines}")
                    self.assertFalse(re.search(r"&&|;|\$\(|<\(", lines[0]), f"{document.name}: {lines[0]}")

    def test_every_script_is_in_the_list(self) -> None:
        for skill in SKILLS:
            text = (skill / "SKILL.md").read_text()
            for script in (skill / "scripts").glob("[a-z]*.py"):
                self.assertIn(f"| `{script.name}` |", text)


if __name__ == "__main__":
    unittest.main()
