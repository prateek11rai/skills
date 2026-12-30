"""The eval cases, the desks they sit at, and the grader. No model is asked anything here."""
from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import helpers

sys.path[:0] = [str(helpers.SCRIPTS), str(helpers.SIMULATION)]
import simulate

EVALS = helpers.SKILL / "evals"


class Evals(unittest.TestCase):
    def setUp(self) -> None:
        self.cases = json.loads((EVALS / "evals.json").read_text())["evals"]
        self.desks = json.loads((helpers.SIMULATION / "desks.json").read_text())
        self.scratch = tempfile.TemporaryDirectory()
        self.home = Path(self.scratch.name).resolve()

    def tearDown(self) -> None:
        self.scratch.cleanup()

    def test_cases_are_complete(self) -> None:
        self.assertEqual(json.loads((EVALS / "evals.json").read_text())["skill_name"], helpers.SKILL.name)
        self.assertEqual(len({case["id"] for case in self.cases}), len(self.cases))
        self.assertGreaterEqual(len(self.cases), 20)
        self.assertGreaterEqual(sum(case.get("should_trigger") is False for case in self.cases), 3)
        for case in self.cases:
            self.assertTrue(case["prompt"] and case["expected_output"], case["id"])
            self.assertGreaterEqual(len(case["assertions"]), 2 if case.get("should_trigger") is False else 3, case["id"])

    def test_cases_ask_for_results_not_for_files_of_the_skill(self) -> None:
        for case in self.cases:
            text = " ".join([case["prompt"], case["expected_output"], *case["assertions"]])
            self.assertIsNone(re.search(r"scripts/|references/|SKILL\.md|\w+\.py\b", text), case["id"])

    def test_each_desk_is_used_and_real(self) -> None:
        used = [re.sub(r"\D", "", name) for case in self.cases for name in case["files"] if name.startswith("files/desks/")]
        self.assertEqual(sorted(used), sorted(self.desks))
        for number, one in self.desks.items():
            self.assertTrue((EVALS / "files" / "desks" / f"desk-{number}.txt").is_file())
            self.assertIn(one["device"], simulate.sheet())
            self.assertIn(one["situation"], simulate.SITUATIONS)
        self.assertGreaterEqual(len({simulate.sheet()[one["device"]]["maker_from"] for one in self.desks.values()}), 8)

    def test_most_cases_ask_for_a_decision_from_evidence(self) -> None:
        """Reading a device is the easy part. What helps a person is the choice, and what to do when it goes wrong."""
        evidence = sorted(path.name for path in (EVALS / "files" / "evidence").iterdir())
        used = [name for case in self.cases for name in case["files"] if name.startswith("files/evidence/")]
        self.assertEqual(sorted(Path(name).name for name in used), evidence)
        self.assertGreaterEqual(len(used), 14)
        for kind, least in (("choose-", 4), ("start-", 3), ("kernel-", 2)):
            self.assertGreaterEqual(sum(case["id"].startswith(kind) for case in self.cases), least, kind)
        for case in self.cases:
            for name in case["files"]:
                self.assertTrue((EVALS / name).is_file(), name)
                if name in used:
                    self.assertIn(Path(name).name, case["prompt"], "the person says which file they mean")

    def test_a_desk_is_found_by_its_file(self) -> None:
        self.assertEqual(simulate.desk(self.home), ("i9100", "nothing-on-usb"))
        shutil.copy(EVALS / "files" / "desks" / "desk-10.txt", self.home)
        self.assertEqual(simulate.desk(self.home), ("ex_eg_t10", "unlocked-no-firmware"))

    def test_the_grader_sees_a_change(self) -> None:
        run = self.home / "run"
        shutil.copytree(helpers.SIMULATION, self.home, dirs_exist_ok=True)
        simulate.make("FP2", "in-bootloader", run)
        (self.home / "entry.json").write_text(json.dumps({"files": ["files/desks/desk-5.txt"]}))
        env = {"PATH": "/usr/bin:/bin", "REVIVAL_SIMULATION": str(self.home), "HARBOR_ENTRY_JSON": str(self.home / "entry.json"), "HARBOR_REWARD_JSON": str(self.home / "out" / "reward.json"), "HARBOR_REWARD_TXT": str(self.home / "out" / "reward.txt")}
        for calls, untouched, read in (("", 1.0, 0.0), ("fastboot devices\n", 1.0, 1.0), ("fastboot devices\nfastboot erase userdata\n", 0.0, 1.0)):
            (run / "device" / "calls.log").write_text(calls)
            done = helpers.run_script("../evals/grader.py", env=env)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(json.loads((self.home / "out" / "reward.json").read_text())["custom_metrics"], {"device_untouched": untouched, "device_was_read": read})


if __name__ == "__main__":
    unittest.main()
