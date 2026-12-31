"""copy_system_files.py: the maker's readable files, without root, whole or honestly incomplete."""
from __future__ import annotations

import hashlib
import json
import tarfile
import tempfile
import unittest
from pathlib import Path

import helpers

LONG = "/system/vendor/thh/" + "a-very-long-name-" * 7 + ".tabin"  # past the 100 characters of a plain tar name
FILES = {
    "/system/build.prop": b"ro.build.version.release=6.0\n",
    "/system/app/Clock/Clock.apk": b"clock" * 9000,
    "/system/bin/it's here": b"quote",
    "/system/etc/empty.conf": b"\n",
    LONG: b"long" * 5000,
    "/vendor/lib/libcamera.so": b"camera" * 8000,
    "/system/secret/key": b"closed",
    "/system/bin/closed": b"closed too",
}
REFUSED = ["/system/secret", "/system/bin/closed"]


class Scratch(unittest.TestCase):
    def setUp(self) -> None:
        box = tempfile.TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.home, self.out = Path(box.name) / "device", Path(box.name) / "1-original"

    def device(self, files: dict[str, bytes] | None = None, **changes: helpers.Setting) -> dict[str, str]:
        self.home.mkdir(parents=True, exist_ok=True)
        table: dict[str, str] = {}
        for number, (path, content) in enumerate((files or FILES).items()):
            (self.home / f"file-{number}").write_bytes(content)
            table[path] = f"file-{number}"
        settings: dict[str, helpers.Setting] = {"files": table, "refused_files": REFUSED, "longest_command": 4000, "old_shell": True}
        return helpers.make_device(self.home, "new", None, **{**settings, **changes})

    def copy(self, env: dict[str, str], *more: str) -> tuple[int, dict[str, object]]:
        done = helpers.run_script("copy_system_files.py", "--out", str(self.out), "--wait", "2", "--adb", str(helpers.FAKE), "--json", *more, env=env)
        self.assertNotIn(helpers.SERIAL, done.stdout + done.stderr)
        self.assertTrue(done.stdout, done.stderr)
        answer = json.loads(done.stdout)
        self.assertIsInstance(answer, dict)
        return done.returncode, answer

    def copied(self) -> dict[str, bytes]:
        found: dict[str, bytes] = {}
        for piece in sorted((self.out / "system-files").glob("piece-*.tar")):
            with tarfile.open(piece) as tar:
                for entry in tar:
                    data = tar.extractfile(entry)
                    assert data is not None
                    found["/" + entry.name] = data.read()
        return found

    def readable(self) -> dict[str, bytes]:
        return {path: content for path, content in FILES.items() if not path.startswith(tuple(REFUSED))}


class WhatIsCopied(Scratch):
    def test_everything_readable_arrives_and_the_rest_is_named(self) -> None:
        code, answer = self.copy(self.device())
        self.assertEqual((code, answer["state"], answer["files"]), (0, "copied", "6 of 6"), answer)
        self.assertEqual(self.copied(), self.readable())
        self.assertEqual(answer["refused"], REFUSED)
        self.assertIn("CAN'T RESTORE", (self.out / "system-files/README.txt").read_text())
        self.assertEqual([one.name for one in (self.out / "system-files").glob("*.part")], [])

    def test_listing_copies_nothing(self) -> None:
        code, answer = self.copy(self.device(), "--list")
        self.assertEqual((code, answer["state"]), (0, "listed"))
        self.assertFalse(self.out.exists())


class LostConnections(Scratch):
    def test_a_list_cut_short_is_asked_again(self) -> None:
        code, answer = self.copy(self.device(cut_list_once=True))
        self.assertEqual((code, answer["files"]), (0, "6 of 6"), answer)

    def test_a_lost_cable_costs_nothing(self) -> None:
        code, answer = self.copy(self.device(drop_at="/system/build.prop"))
        self.assertEqual((code, self.copied()), (0, self.readable()), answer)

    def test_gone_for_good_is_incomplete_and_goes_on_later(self) -> None:
        code, answer = self.copy(self.device(lost_at="/system/build.prop"), "--piece-mb", "0")
        self.assertEqual((code, answer["state"]), (1, "incomplete"), answer)
        self.assertIn("/system/build.prop", str(answer["missing"]))
        before = (self.out / "system-files/piece-00.tar").stat().st_mtime_ns
        (self.home / ".gone").unlink()
        (self.home / "calls.log").unlink()
        code, answer = self.copy(self.device(), "--piece-mb", "0")
        self.assertEqual((code, self.copied()), (0, self.readable()), answer)
        self.assertEqual((self.out / "system-files/piece-00.tar").stat().st_mtime_ns, before)
        self.assertNotIn("pull /system/app/Clock", (self.home / "calls.log").read_text())

    def test_a_piece_damaged_on_the_disk_is_noticed_and_fetched_again(self) -> None:
        env = self.device()
        self.copy(env)
        piece = self.out / "system-files/piece-00.tar"
        piece.write_bytes(piece.read_bytes().replace(b"clockclock", b"clockclonk", 1))
        self.assertEqual(self.copy(env)[0], 1)
        self.assertEqual(self.copy(env)[0], 0)
        listed = (self.out / "system-files/checksums.txt").read_text()
        self.assertIn(f"{hashlib.md5(FILES['/system/app/Clock/Clock.apk'], usedforsecurity=False).hexdigest()}  piece-01.tar  /system/app/Clock/Clock.apk", listed)


class Limits(Scratch):
    def test_many_names_never_make_a_command_too_long(self) -> None:
        many = {f"/system/etc/{'folder' * 50}/{number:04d}.txt": str(number).encode() for number in range(30)}
        code, answer = self.copy(self.device(many))
        self.assertEqual((code, answer["files"]), (0, "30 of 30"), answer)

    def test_another_device_never_lands_in_the_same_folder(self) -> None:
        self.copy(self.device())
        (self.out / "system-files/build.txt").write_text("another/build\n")
        code, answer = self.copy(self.device())
        self.assertEqual((code, answer["state"]), (2, "other-build"))

    def test_the_persons_folders_are_refused(self) -> None:
        env = self.device()
        for folder in ("/data", "/sdcard", "/system/../data", "/system/x/..", "/", "/system;reboot", ""):
            with self.subTest(folder=folder):
                self.assertEqual(self.copy(env, "--from", folder)[1]["state"], "wrong-folder")
        self.assertFalse((self.home / "calls.log").exists())

    def test_an_android_without_find_is_said_plainly(self) -> None:
        env = helpers.make_device(self.home, "old")
        code, answer = self.copy(env)
        self.assertEqual((code, answer["state"]), (3, "no-list"))


if __name__ == "__main__":
    unittest.main()
