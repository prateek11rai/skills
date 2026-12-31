"""The firmware copy, against made-up devices: what is copied, how it is checked, what happens when it goes wrong."""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path

import helpers
from helpers import MIB, NEW_AREAS, OLD_AREAS


def rows(found: object) -> dict[str, dict[str, object]]:
    """A list of JSON objects, by their name."""
    return {str(row["name"]): row for row in found if isinstance(row, dict)} if isinstance(found, list) else {}


class CopyTest(unittest.TestCase):
    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory()
        self.home = Path(self.scratch.name)
        self.out = self.home / "1-original"

    def tearDown(self) -> None:
        self.scratch.cleanup()

    def copy(self, kind: str, *args: str, **changes: helpers.Setting) -> tuple[int, dict[str, object]]:
        env = helpers.make_device(self.home / "device", kind, **changes) if not (self.home / "device").exists() else {**os.environ, "FAKE_ADB_DEVICE": str(self.home / "device")}
        done = helpers.run_script("copy_partitions.py", "--adb", str(helpers.FAKE), "--out", str(self.out), "--json", "--stall", "5", *args, env=env)
        self.assertTrue(done.stdout.strip(), done.stderr)
        return done.returncode, json.loads(done.stdout)

    def manifest(self) -> dict[str, dict[str, object]]:
        return rows(json.loads((self.out / "manifest.json").read_text())["areas"])

    def test_no_root_is_a_stop(self) -> None:
        code, result = self.copy("new")
        self.assertEqual((code, result["state"]), (3, "no-root"))
        self.assertFalse(self.out.exists(), "nothing may be created when nothing can be copied")

    def test_no_names_is_a_stop_not_a_small_backup(self) -> None:
        env = helpers.make_device(self.home / "device", "new", {helpers.BY_NAME: "ls: not found\n"}, uid=0)
        for args in ([], ["--list"]):
            done = helpers.run_script("copy_partitions.py", "--adb", str(helpers.FAKE), "--out", str(self.out), "--json", *args, env=env)
            self.assertEqual((done.returncode, json.loads(done.stdout)["state"]), (1, "no-names"))
            self.assertFalse(self.out.exists())
        code, result = self.copy("new", "--whole")
        self.assertEqual((code, result["state"]), (0, "copied"), result)

    def test_adb_root_refused_on_a_user_build(self) -> None:
        code, result = self.copy("new", "--adb-root")
        self.assertEqual(code, 3)
        self.assertIn("refused", str(result["note"]))

    def test_copies_equal_the_storage(self) -> None:
        code, result = self.copy("new", "--adb-root", adb_root=True)
        self.assertEqual((code, result["state"]), (0, "copied"), result)
        for name, start, size, _number in NEW_AREAS:
            folder = "private" if name in ("modemst1", "persist") else "partitions"
            target = self.out / folder / f"{name}.img"
            if name in ("cache", "userdata"):
                self.assertFalse(target.exists(), f"{name} holds the person's data and is left out by default")
            else:
                self.assertEqual(target.read_bytes(), helpers.region(start, size), name)
        self.assertEqual((self.out / "partitions/partition-table-mmcblk0.img").read_bytes(), helpers.region(0, MIB))
        self.assertTrue((self.out / "partitions/mmcblk0boot0.img").is_file())
        self.assertFalse(list(self.out.rglob("*.part")))

    def test_records_match_the_files(self) -> None:
        self.copy("new", "--su", su="c")
        pairs = [line.split("  ") for line in (self.out / "SHA256SUMS").read_text().splitlines()]
        sums = {name: digest for digest, name in pairs}
        self.assertEqual(len(sums), 9)
        for name, digest in sums.items():
            self.assertEqual(hashlib.sha256((self.out / name).read_bytes()).hexdigest(), digest, name)
        entry = self.manifest()["boot"]
        self.assertEqual((entry["file"], entry["size"], entry["private"]), ("partitions/boot.img", 3 * MIB, False))
        self.assertIn("sha256sum on the device", str(entry["checked"]))
        self.assertNotIn(helpers.SERIAL, (self.out / "manifest.json").read_text())

    def test_both_kinds_of_su(self) -> None:
        code, _result = self.copy("new", "--su", "--only", "boot", su="0")
        self.assertEqual(code, 0)
        self.assertEqual((self.out / "partitions/boot.img").read_bytes(), helpers.region(1 * MIB, 3 * MIB))

    def test_with_data_goes_to_private(self) -> None:
        code, _result = self.copy("new", "--su", "--with-data", su="c")
        self.assertEqual(code, 0)
        self.assertEqual((self.out / "private/userdata.img").read_bytes(), helpers.region(15 * MIB, 4 * MIB))

    def test_whole_storage(self) -> None:
        code, _result = self.copy("new", "--su", "--whole", su="c")
        self.assertEqual(code, 0)
        self.assertEqual((self.out / "private/mmcblk0.img").read_bytes(), helpers.disk_bytes())
        self.assertFalse((self.out / "private/mmcblk1.img").exists(), "the memory card is not the device's storage")

    def test_list_copies_nothing(self) -> None:
        code, result = self.copy("new", "--su", "--list", su="c")
        self.assertEqual((code, result["state"]), (0, "listed"))
        listed = rows(result["areas"])
        self.assertEqual(listed["modemst1"]["goes_to"], "private")
        self.assertEqual(listed["userdata"]["goes_to"], "")
        self.assertFalse(self.out.exists())

    def test_unknown_name(self) -> None:
        code, result = self.copy("new", "--su", "--only", "boot,nosuch", su="c")
        self.assertEqual((code, result["state"]), (2, "unknown-areas"))

    def test_a_lost_connection_continues(self) -> None:
        code, _result = self.copy("new", "--su", "--only", "system", su="c", drop_after=2 * MIB + 1000)
        self.assertEqual(code, 0)
        self.assertTrue((self.home / "device/.drop-happened").exists(), "the fault must really have happened")
        self.assertEqual((self.out / "partitions/system.img").read_bytes(), helpers.region(7 * MIB, 6 * MIB))

    def test_one_wrong_read_is_caught_and_repeated(self) -> None:
        code, _result = self.copy("new", "--su", "--only", "boot", su="c", flip_once="/dev/block/mmcblk0p1")
        self.assertEqual(code, 0)
        self.assertTrue((self.home / "device/.flip-happened").exists())
        self.assertEqual((self.out / "partitions/boot.img").read_bytes(), helpers.region(1 * MIB, 3 * MIB))

    def test_a_copy_that_stays_wrong_fails(self) -> None:
        code, result = self.copy("new", "--su", "--only", "boot,recovery", "--retries", "1", su="c", flip_always="/dev/block/mmcblk0p1")
        self.assertEqual((code, result["state"]), (1, "incomplete"))
        self.assertFalse((self.out / "partitions/boot.img").exists(), "a copy that failed its check must not look finished")
        self.assertEqual(list(self.manifest()), ["recovery"])
        self.assertNotIn("boot.img", (self.out / "SHA256SUMS").read_text())

    def test_without_a_checksum_program_two_reads_are_compared(self) -> None:
        code, _result = self.copy("new", "--su", "--only", "boot", su="c", hashers=[], flip_once="/dev/block/mmcblk0p1")
        self.assertEqual(code, 0)
        self.assertIn("second read", str(self.manifest()["boot"]["checked"]))
        self.assertEqual((self.out / "partitions/boot.img").read_bytes(), helpers.region(1 * MIB, 3 * MIB))

    def test_a_second_run_keeps_what_is_done(self) -> None:
        self.copy("new", "--su", "--only", "boot", su="c")
        before = (self.out / "partitions/boot.img").stat().st_mtime_ns
        code, result = self.copy("new", "--su", "--only", "boot,recovery")
        self.assertEqual((code, result["copied"]), (0, 2))
        self.assertEqual((self.out / "partitions/boot.img").stat().st_mtime_ns, before)

    def test_names_from_the_emmc_list(self) -> None:
        listing = "".join(f'emmc_p{number}: 00000400 00001800 "{name}"\n' for name, number in (("boot", 1), ("proinfo", 3)))
        env = helpers.make_device(self.home / "device", "new", {helpers.BY_NAME: "", "cat /proc/emmc": listing}, uid=0)
        done = helpers.run_script("copy_partitions.py", "--adb", str(helpers.FAKE), "--out", str(self.out), "--list", "--json", env=env)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        found = rows(json.loads(done.stdout)["areas"])
        self.assertEqual((found["boot"]["goes_to"], found["boot"]["where"]), ("partitions", "/dev/block/mmcblk0p1"))
        self.assertEqual(found["proinfo"]["goes_to"], "private")

    def test_old_mediatek_addresses(self) -> None:
        code, result = self.copy("old", "--adb-root", "--via-device-storage", adb_root=True)
        self.assertEqual((code, result["state"]), (0, "copied"), result)
        for name, start, size, _number in OLD_AREAS:
            folder = "private" if name in ("pro_info", "nvram") else "partitions"
            if name not in ("cache", "usrdata", "fat"):
                self.assertEqual((self.out / folder / f"{name}.img").read_bytes(), helpers.region(start, size), name)
        self.assertEqual(set(rows(result["not_copied"])), {"preloader", "bmtpool"})
        self.assertFalse(list((self.home / "device/storage").iterdir()), "the temporary file must be gone from the device")
        checks = {name: str(entry["checked"]) for name, entry in self.manifest().items()}
        self.assertIn("md5 on the device", checks["android"])
        self.assertIn("second read", checks["nvram"])

    def test_old_android_with_su_needs_consent_for_device_storage(self) -> None:
        code, result = self.copy("old", "--su", su="c")
        self.assertEqual((code, result["state"]), (3, "no-way"))
        self.assertFalse((self.home / "device/storage").exists(), "nothing may be written on the device without the option")

    def test_old_android_whole_storage_by_pull(self) -> None:
        code, _result = self.copy("old", "--adb-root", "--whole", adb_root=True)
        self.assertEqual(code, 0)
        self.assertEqual((self.out / "private/mmcblk0.img").read_bytes(), helpers.disk_bytes())
        self.assertFalse((self.home / "device/storage").exists())


if __name__ == "__main__":
    unittest.main()
