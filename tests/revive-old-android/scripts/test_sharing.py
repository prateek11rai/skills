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

    def start(self, repo: Path, role: str) -> subprocess.CompletedProcess[str]:
        repo.mkdir(parents=True, exist_ok=True)
        return helpers.run_script("repos.py", "start", str(self.folder), str(repo), "--role", role, "--android", "8.1", "--system", "lineage-15.1")

    def test_both_repositories_name_the_skill_first(self) -> None:
        for role, front in (("device", "README.md"), ("kernel", ".github/README.md")):
            repo = self.home / f"android_{role}_examplebrand_tab73g"
            self.assertEqual(self.start(repo, role).returncode, 0)
            first = (repo / front).read_text().splitlines()[0]
            self.assertIn("github.com/prateek11rai/skills/tree/main/skills/revive-old-android", first)
            self.assertIn("npx skills add prateek11rai/skills --skill revive-old-android", first)
            self.assertIn("ExampleBrand Tab 7", (repo / front).read_text())
            self.assertIn("revive-old-android", (repo / "AGENTS.md").read_text())
            self.assertFalse([path for path in repo.rglob("*") if path.is_file() and "{{" in path.read_text()], "every place is filled in")
            said = helpers.run_script("repos.py", "check", str(repo))
            self.assertEqual(said.returncode, 1, "a starter still has open places")
            self.assertIn("TODO", said.stdout)
            self.assertNotIn("doesn't name the skill", said.stdout)
            (repo / front).write_text("# My port\n")
            self.assertIn("doesn't name the skill", helpers.run_script("repos.py", "check", str(repo)).stdout)

    def test_a_finished_repository_passes(self) -> None:
        repo = self.home / "android_device_examplebrand_tab73g"
        self.start(repo, "device")
        helpers.run_script("repos.py", "card", str(self.folder), str(repo), "--android", "8.1", "--system", "lineage-15.1", "--state", "boots")
        for page in repo.rglob("*.md"):
            page.write_text(page.read_text().replace("TODO", "Done"))
        done = helpers.run_script("repos.py", "check", str(repo))
        self.assertEqual(done.returncode, 0, done.stdout)
        shutil.rmtree(repo / "tests")
        self.assertIn("tests/ holds no test", helpers.run_script("repos.py", "check", str(repo)).stdout)

    def test_starting_twice_keeps_what_was_written(self) -> None:
        (self.repo / "README.md").write_text("mine\n")
        said = self.start(self.repo, "device").stdout
        self.assertEqual((self.repo / "README.md").read_text(), "mine\n")
        self.assertIn("Put this line at its top", said)

    def test_the_test_bed_works_from_the_first_day(self) -> None:
        """tests/run.py passes on a fresh repository, and notices a broken link, a broken script and a lost credit."""
        repo = self.home / "android_device_examplebrand_tab73g"
        self.start(repo, "device")
        run = [sys.executable, "-B", str(repo / "tests" / "run.py")]
        fresh = subprocess.run(run, capture_output=True, text=True, check=False)
        self.assertEqual(fresh.returncode, 0, fresh.stdout + fresh.stderr)
        self.assertIn("SKIP  tests/simulated", fresh.stdout)
        for name, text, wanted in (("docs/building.md", "[a](gone.md)\n", "links to nothing: gone.md"), ("install/backup.py", "def x(:\n", "install/backup.py"), ("README.md", "# My port\n", "isn't named")):
            before = (repo / name).read_text() if (repo / name).is_file() else ""
            (repo / name).write_text(text)
            broken = subprocess.run(run, capture_output=True, text=True, check=False)
            self.assertEqual(broken.returncode, 1, name)
            self.assertIn(wanted, broken.stdout)
            (repo / name).write_text(before)

    def test_the_test_bed_on_a_simulated_device(self) -> None:
        repo, tools = self.home / "android_device_examplebrand_tab73g", self.home / "bin"
        self.start(repo, "device")
        (repo / "revival.json").write_text('{"android": "8.1"}')
        tools.mkdir()
        answers = {"get-state": "device", "getprop sys.boot_completed": "1", "cat /proc/uptime": "600.1 1.0", "getprop ro.build.version.release": "8.1.0", "uname -r": "3.10.108", "wm size": "Physical size: 800x1280", "getevent -p": "0035  : value 0", "dumpsys battery": "level: 71\n voltage: 3950\n temperature: 270", "cat /proc/asound/cards": " 0 [card]: x"}
        (tools / "adb").write_text(f"#!{sys.executable}\nimport sys\nprint({answers!r}.get(sys.argv[-1], ''))\n")
        (tools / "adb").chmod(0o755)
        env = {**os.environ, "PATH": str(tools)}
        run = [sys.executable, "-B", str(repo / "tests" / "run.py"), "device"]
        good = subprocess.run([*run, "started", "system", "screen", "battery", "sound", "crashes"], env=env, capture_output=True, text=True, check=False)
        self.assertEqual((good.returncode, good.stdout.count("PASS")), (0, 7), good.stdout)
        bad = subprocess.run([*run, "camera", "wifi"], env=env, capture_output=True, text=True, check=False)
        self.assertEqual((bad.returncode, bad.stdout.count("FAIL"), bad.stdout.count("SKIP")), (1, 1, 1), bad.stdout)
        (tools / "adb").unlink()
        self.assertEqual(subprocess.run(run, env=env, capture_output=True, check=False).returncode, 2, "no device")

    def test_the_kernel_check_compares_values(self) -> None:
        repo = self.home / "android_kernel_examplebrand_tab73g"
        self.start(repo, "kernel")
        folder = repo / "tools" / "tab73g"
        run = [sys.executable, "-B", str(folder / "check.py")]
        self.assertEqual(subprocess.run(run, capture_output=True, check=False).returncode, 1, "no value compared yet")
        (repo / "battery.h").write_text("#define V_CHARGE_MAX 4350000\n")
        row = {"what": "highest charging voltage", "file": "battery.h", "find": r"V_CHARGE_MAX\s+(\d+)", "original": "4200000", "read_from": "boot.img"}
        for change, code in (({}, 1), ({"original": "4350000"}, 0), ({"ours": "4350000"}, 1), ({"ours": "4350000", "because": "tested"}, 0), ({"find": "V_OTHER (.)"}, 1)):
            (folder / "values.json").write_text(json.dumps([{**row, **change}]))
            self.assertEqual(subprocess.run(run, capture_output=True, check=False).returncode, code, change)

    def test_finds_the_devices_numbers_in_files(self) -> None:
        (self.repo / "README.md").write_text("A tablet\n")
        self.assertEqual(self.check()[0], 0)
        (self.repo / "boot.img").write_bytes(b"\0\1" + helpers.SERIAL.lower().encode() + b"\0")
        code, said = self.check()
        self.assertEqual(code, 1)
        self.assertIn("ro.serialno", said)
        self.assertNotIn(helpers.SERIAL, said, "the value itself is not printed")

    def test_finds_a_serial_that_a_mac_wrote_as_hex(self) -> None:
        (self.repo / "usb.txt").write_text(f'"UsbDeviceSignature" = <8317{helpers.SERIAL.encode().hex()}00>\n')
        code, said = self.check()
        self.assertEqual(code, 1)
        self.assertIn("written as hex", said)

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
