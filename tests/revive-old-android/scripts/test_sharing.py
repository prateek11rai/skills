"""Names of the repositories, the search for private things, and the problem report."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import helpers

sys.path.insert(0, str(helpers.SCRIPTS))
import _private as private

IMEI = "356938035643809"
GIT = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}


class Sharing(unittest.TestCase):
    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory()
        self.home = Path(self.scratch.name).resolve()
        self.folder = self.home / "examplebrand-tab-7"
        raw = self.folder / "1-original" / "report" / "raw"
        raw.mkdir(parents=True)
        (self.folder / "log.md").write_text(f"# log\n\n- 2026-01-01 10:00  wrote recovery on {helpers.SERIAL} from {Path.home()}/x\n")
        (raw / "getprop.txt").write_text(f"[ro.serialno]: [{helpers.SERIAL}]\n[gsm.operator.alpha]: [{helpers.OPERATOR},]\n[ro.product.model]: [Tab 7]\n[ro.boot.btmacaddr]: [00:00:00:00:00:00]\n")
        summary = {"identity": {"brand": "ExampleBrand", "model": "Tab 7", "code_name": "tab7_3g", "board": "tab7"}, "chip": {"evidence": "MT8312"}, "android": {"version": "4.2.2"}, "kernel": {"version": "3.4.67"}, "lock": {"state": "silent"}}
        (self.folder / "1-original" / "report" / "summary.json").write_text(json.dumps(summary))
        self.repo = self.home / "repo"
        self.repo.mkdir()

    def tearDown(self) -> None:
        self.scratch.cleanup()

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=example-owner", "-c", "user.email=1+example-owner@users.noreply.github.com", *args], check=True, capture_output=True, env=GIT)

    def check(self, *args: str) -> tuple[int, str]:
        done = helpers.run_script("check_private.py", str(self.folder), str(self.repo), *args)
        return done.returncode, done.stdout + done.stderr

    def test_names_and_branches(self) -> None:
        done = helpers.run_script("repos.py", "names", str(self.folder), "--android", "8.1", "--system", "lineage-15.1", "--json")
        found = json.loads(done.stdout)
        self.assertEqual((found["kernel"]["name"], found["kernel"]["default_branch"]), ("android_kernel_examplebrand_tab73g", "android-8.1"))
        self.assertEqual((found["device"]["name"], found["device"]["default_branch"]), ("android_device_examplebrand_tab73g", "lineage-15.1"))
        self.assertEqual(found["kernel"]["folder"], str(self.folder / "3-work" / "android_kernel_examplebrand_tab73g"))
        self.assertIn("revive-old-android", found["topics"])
        elsewhere = helpers.run_script("repos.py", "names", str(self.folder), "--android", "8.1", "--system", "lineage-15.1", "--where", str(self.home / "code"), "--json")
        self.assertEqual(json.loads(elsewhere.stdout)["device"]["folder"], str(self.home / "code" / "android_device_examplebrand_tab73g"))
        self.assertEqual(helpers.run_script("repos.py", "names", str(self.folder), "--android", "8.1; rm", "--system", "x").returncode, 2)

    def test_the_card_holds_nothing_private(self) -> None:
        done = helpers.run_script("repos.py", "card", str(self.folder), str(self.repo), "--android", "11", "--system", "lineage-18.1", "--state", "boots", "--sibling", "a phone")
        self.assertEqual(done.returncode, 0, done.stderr)
        card = json.loads((self.repo / "revival.json").read_text())
        self.assertEqual((card["system"], card["state"], card["device"]["chip"], card["made_with"]), ("lineage-18.1", "boots", "MT8312", "revive-old-android"))
        self.assertEqual(self.check()[0], 0)

    def test_finds_the_devices_numbers_in_files(self) -> None:
        (self.repo / "README.md").write_text("A tablet\n")
        self.assertEqual(self.check()[0], 0)
        (self.repo / "boot.img").write_bytes(b"\0\1" + helpers.SERIAL.lower().encode() + b"\0")
        code, said = self.check()
        self.assertEqual(code, 1)
        self.assertIn("ro.serialno", said)
        self.assertNotIn(helpers.SERIAL, said, "the value itself is not printed")

    def test_finds_general_patterns_and_pictures(self) -> None:
        (self.repo / "notes.txt").write_text(f"imei {IMEI}\nmac 0a:1b:2c:3d:4e:5f\nmail someone@company.test\n-----BEGIN RSA PRIVATE KEY-----\n")
        (self.repo / "shot.png").write_bytes(b"\x89PNG\0")
        code, said = self.check()
        self.assertEqual(code, 1)
        for kind in ("IMEI", "hardware address", "e-mail", "private key", "LOOK"):
            self.assertIn(kind, said)
        self.assertNotIn(IMEI, said)
        (self.repo / "notes.txt").write_text("mail someone@company.test\n")
        self.assertEqual(self.check("--allow", "someone@company.test")[0], 0)

    @unittest.skipUnless(shutil.which("git"), "needs git")
    def test_finds_what_a_later_commit_removed(self) -> None:
        self.git("init", "-q", "-b", "main")
        (self.repo / "a.txt").write_text("fine\n")
        self.git("add", ".")
        self.git("commit", "-qm", "start")
        self.git("tag", "original")
        self.assertEqual(self.check()[0], 0)
        (self.repo / "a.txt").write_text(f"serial {helpers.SERIAL}\n")
        self.git("commit", "-qam", "oops")
        (self.repo / "a.txt").write_text("fine\n")
        self.git("commit", "-qam", "remove it")
        code, said = self.check()
        self.assertEqual(code, 1)
        self.assertIn("commit ", said)
        self.assertEqual(self.check("--base", "original")[0], 1)
        self.assertEqual(self.check("--base", "HEAD")[0], 0, "commits the base already has are left out")
        self.assertEqual(self.check("--base", "nosuchref")[0], 2, "a wrong base is an error, not a clean result")

    def test_problem_report_is_clean_and_sends_nothing(self) -> None:
        output = self.home / "out.txt"
        output.write_text(f"error on {helpers.SERIAL}\nnetwork {helpers.OPERATOR}\nimei {IMEI}\n")
        done = helpers.run_script("problem_report.py", str(self.folder), "--stage", "Backup", "--happened", f"copy failed in {Path.home()}/tab", "--expected", "a copy", "--output", str(output))
        self.assertEqual(done.returncode, 0, done.stderr)
        text = (self.folder / "3-work" / "problem-report.md").read_text()
        for secret in (helpers.SERIAL, helpers.OPERATOR, IMEI, str(Path.home())):
            self.assertNotIn(secret, text)
        for wanted in ("Stage: Backup", "Skill version: 0.", "Chip: MT8312", "Model: Tab 7", "wrote recovery"):
            self.assertIn(wanted, text)

    def test_placeholders_are_not_secrets(self) -> None:
        kinds = [one.kind for one in private.of_the_device(self.folder)]
        self.assertFalse(any("btmacaddr" in kind for kind in kinds), kinds)
        self.assertEqual(private.kinds_in("git@github.com:x/y.git 00:00:00:00:00:00 1+a@users.noreply.github.com", [], []), [])


if __name__ == "__main__":
    unittest.main()
