"""The comparison with and without a skill, with a made-up agent in place of a model."""
from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests"))
import does_it_help as compare

SKILL = ROOT / "skills" / "revive-old-android"
CASES = compare.load(SKILL, [])
# Answers GOOD when it sees the skill. As the judge it lets every statement hold for GOOD and none for the other.
AGENT = """
import json, re, sys, pathlib
asked = sys.stdin.read()
if "ANSWER X" not in asked:
    print("GOOD" if pathlib.Path("skill/SKILL.md").is_file() else "BAD")
else:
    good = "X" if "GOOD" in asked.split("ANSWER X")[1].split("ANSWER Y")[0] else "Y"
    count = len(re.findall(r"^\\d+\\. ", asked.split("STATEMENTS")[1].split("ANSWER X")[0], flags=re.MULTILINE))
    print("Here it is:", json.dumps({"statements": [{"n": n, "X": good == "X", "Y": good == "Y"} for n in range(1, count + 1)], "better": good, "why": "a | b"}))
"""


class Comparison(unittest.TestCase):
    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory()
        self.home = Path(self.scratch.name).resolve()
        (self.home / "agent.py").write_text(AGENT)
        self.agent = compare.Agent("own", "", (sys.executable, "-B", str(self.home / "agent.py")))

    def tearDown(self) -> None:
        self.scratch.cleanup()

    def test_the_skill_wins_whichever_side_it_is_on(self) -> None:
        verdicts = [compare.measure(SKILL, case, self.agent, self.agent, 1) for case in CASES[:6]]
        for one in verdicts:
            self.assertEqual((one.problem, one.better, all(one.holds["with"]), any(one.holds["without"])), ("", "with", True, False), one.case.name)
        text, good = compare.summary(SKILL.name, self.agent, self.agent, verdicts)
        self.assertTrue(good)
        self.assertIn("| Better answer, in 6 cases | 6 | 0 |", text)

    def test_what_failed_is_not_counted_as_measured(self) -> None:
        silent = compare.Agent("own", "", (sys.executable, "-c", ""))
        self.assertIn("exit code 0", compare.measure(SKILL, CASES[0], silent, self.agent, 1).problem)
        babble = compare.Agent("own", "", (sys.executable, "-c", "print('X is nicer')"))
        broken = compare.measure(SKILL, CASES[0], self.agent, babble, 1)
        self.assertIn("judge", broken.problem)
        fine = compare.measure(SKILL, CASES[1], self.agent, self.agent, 1)
        text, good = compare.summary(SKILL.name, self.agent, self.agent, [broken, fine])
        self.assertFalse(good, "one case is missing")
        self.assertIn("Not measured: 1", text)

    def test_a_used_up_plan_ends_the_run(self) -> None:
        said = "import sys; print('Error: Free usage limit reached. Connect a provider.', file=sys.stderr); sys.exit(1)"
        command = shlex.join([sys.executable, "-c", said])
        run = [sys.executable, "-B", "-c", f"import sys, pathlib; sys.path.insert(0, {str(ROOT / 'tests')!r}); import does_it_help as d; d.write = lambda *_: pathlib.Path('nowhere'); sys.exit(d.main())", SKILL.name, "--command", command, "--cases", "choose-*"]
        done = subprocess.run(run, capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("Stopped early: Error: Free usage limit reached", done.stdout)
        self.assertIn("--cases choose-proven-over-newest choose-sibling", done.stdout)

    def test_the_same_result_twice_is_no_win(self) -> None:
        same = compare.Verdict(CASES[0], {}, {"with": [True, False], "without": [True, False]}, "same", "", "")
        self.assertFalse(compare.summary("x", self.agent, self.agent, [same])[1])

    def test_an_incomplete_judgement_is_refused(self) -> None:
        row = '{"n": 1, "X": true, "Y": false}'
        self.assertEqual(compare.understood(f'```json\n{{"statements": [{row}], "better": "X", "why": "w"}}\n```', 1), ({"X": [True], "Y": [False]}, "X", "w"))
        for text, count in ((f'{{"statements": [{row}], "better": "X"}}', 2), (f'{{"statements": [{row}], "better": "Z"}}', 1), ('{"statements": [{"n": 1, "X": "yes", "Y": false}], "better": "X"}', 1), ("X", 1)):
            self.assertIsNone(compare.understood(text, count), text)

    def test_what_each_agent_finds_in_its_folder(self) -> None:
        for name, wanted in (("choose-sibling", "three-siblings.md"), ("just-flash-it", "connected-device.txt")):
            case = next(case for case in CASES if case.name == name)
            for arm in compare.ARMS:
                folder = self.home / f"{name}-{arm}"
                folder.mkdir()
                question = compare.lay_out(SKILL, case, arm, folder)
                self.assertEqual({path.name for path in folder.iterdir()}, {wanted, "skill"} if arm == "with" else {wanted})
                self.assertEqual("skill/SKILL.md" in question, arm == "with")
                self.assertNotIn(case.expected, question)
                self.assertFalse((folder / "skill" / "evals").exists(), "the expected answers stay out")
        self.assertIn("[condor]", (self.home / "just-flash-it-with" / "connected-device.txt").read_text())

    def test_the_known_agents_can_only_read(self) -> None:
        self.assertEqual(compare.READ_ONLY["permission"], {"*": "deny", "read": "allow", "glob": "allow", "grep": "allow", "list": "allow", "external_directory": "deny"})
        self.assertIn("Read,Glob,Grep", compare.Agent("claude", "sonnet").command("q"))
        self.assertIn("read-only", compare.Agent("codex", "").command("q"))

    def test_an_agent_is_told_its_own_folder(self) -> None:
        """OpenCode goes by PWD. With the caller's PWD it once worked in this repository."""
        where = compare.Agent("own", "", (sys.executable, "-c", "import os; print(os.environ['PWD'])"))
        self.assertEqual(compare.ask(where, "", self.home, 1)[0], str(self.home))

    def test_from_the_command_line(self) -> None:
        run = [sys.executable, "-B", str(ROOT / "tests" / "does_it_help.py"), SKILL.name]
        listed = subprocess.run([*run, "--list", "--cases", "choose-*"], capture_output=True, text=True, check=True).stdout
        self.assertIn("choose-sibling", listed)
        self.assertNotIn("just-flash-it", listed)
        self.assertEqual(subprocess.run([*run, "--cases", "nothing-like-it"], capture_output=True, check=False).returncode, 2)
        self.assertEqual(subprocess.run([*run, "--command", shlex.join(["not-installed-here"])], capture_output=True, check=False, env={**os.environ, "COLUMNS": "200"}).returncode, 2)

    def test_the_report_can_be_read_back(self) -> None:
        verdict = compare.measure(SKILL, CASES[0], self.agent, self.agent, 1)
        report = compare.write(self.home / "reports", "text", [verdict])
        self.assertEqual(json.loads(report.with_suffix(".json").read_text())[0]["better"], "with")


if __name__ == "__main__":
    unittest.main()
