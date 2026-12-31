"""Where the revival folder goes, the device folder's life, and finding adb."""
from __future__ import annotations

import hashlib
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path

import helpers

sys.path.insert(0, str(helpers.SCRIPTS))
import _shared as shared
import device_folder


class Scratch(unittest.TestCase):
    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory()
        self.home = Path(self.scratch.name).resolve()

    def tearDown(self) -> None:
        self.scratch.cleanup()


class WhereThingsGo(Scratch):
    def test_cloud_folders_are_recognised(self) -> None:
        synced = ("/Users/x/Library/CloudStorage/OneDrive-Personal/Desktop", "/home/x/Dropbox/Desktop", "/Users/x/Library/Mobile Documents/com~apple~CloudDocs/Desktop", "/home/x/Nextcloud/Desktop")
        for folder in synced:
            self.assertTrue(shared.synced_by(Path(folder)), folder)
        for folder in ("/home/x/Desktop", "/Users/x/Desktop", "/home/example/Desktop", "/home/x/Toolbox/Desktop"):
            self.assertEqual(shared.synced_by(Path(folder)), "", folder)

    def test_base_can_be_chosen(self) -> None:
        self.assertEqual(shared.revival_base(str(self.home / "a")).path, self.home / "a")
        os.environ[shared.BASE_ENV] = str(self.home / "b")
        try:
            self.assertEqual(shared.revival_base(None).path, self.home / "b")
        finally:
            del os.environ[shared.BASE_ENV]
        self.assertEqual(shared.revival_base(None).path.name, shared.BASE_NAME)

    def test_adb_device_list(self) -> None:
        text = (
            "* daemon not running; starting now at tcp:5037\n* daemon started successfully\nList of devices attached\n"
            "ABC123                 device usb:1-1 product:x model:Tab_7 device:y transport_id:3\n"
            "ZZ9    no permissions (user in plugdev group; are your udev rules wrong?); see [http://developer.android.com/tools/device.html] usb:1-2\n"
            "QQ1\tunauthorized\n\n"
        )
        found = shared.parse_devices(text)
        self.assertEqual([(one.serial, one.state) for one in found], [("ABC123", "device"), ("ZZ9", "no permissions"), ("QQ1", "unauthorized")])
        self.assertEqual(found[0].details["model"], "Tab_7")

    def test_a_serial_is_shown_by_its_end(self) -> None:
        self.assertEqual(shared.short("SECRETSERIAL0001"), "...001")
        self.assertEqual((shared.full_name("Lenovo", "Lenovo K50a40"), shared.full_name("samsung", "GT-P3100")), ("Lenovo K50a40", "samsung GT-P3100"))

    def test_both_kinds_of_emmc_list(self) -> None:
        mediatek = 'partno:    start_sect   nr_sects  partition_name\nemmc_p7: 0000b400 00008000 "boot"\n'
        htc = 'dev:        size     erasesize name\nmmcblk0p17: 00040000 00000200 "boot"\n'
        self.assertEqual(shared.emmc_names(mediatek), {"boot": "/dev/block/mmcblk0p7"})
        self.assertEqual(shared.emmc_names(htc), {"boot": "/dev/block/mmcblk0p17"})

    def test_answers_that_mean_absent(self) -> None:
        for answer in ("", "\n", "/system/bin/sh: wm: not found\n", "cat: /proc/mtd: No such file or directory\n", "ls: /dev/block: Permission denied\n"):
            self.assertTrue(shared.missing(answer), answer)
        self.assertFalse(shared.missing("Physical size: 1024x600\n"))


class DeviceFolder(Scratch):
    def make(self) -> Path:
        result = device_folder.create(shared.Base(self.home, "test"), "ExampleBrand", "Tab 7 HD")
        return Path(str(result["folder"]))

    def test_names(self) -> None:
        cases = {("iBall", "iBall Slide 3G 7271-HD70"): "iball-slide-3g-7271-hd70", ("Samsung", "GT-P3100"): "samsung-gt-p3100", ("", "Tab (2014)/x"): "tab-2014-x", ("A&B", "  "): "a-b"}
        for (brand, model), wanted in cases.items():
            self.assertEqual(device_folder.folder_name(brand, model), wanted)
        self.assertEqual(device_folder.create(shared.Base(self.home, "test"), "!!", "??")["state"], "failed")

    def test_the_brand_is_said_once(self) -> None:
        said = {("iBall", "iBall Slide 3G"): "iBall Slide 3G", ("samsung", "GT-P3100"): "samsung GT-P3100", ("", " Tab 7 "): "Tab 7", ("Example", "Examplepad 2"): "Example Examplepad 2"}
        for (brand, model), wanted in said.items():
            self.assertEqual(device_folder.device_name(brand, model), wanted)
        folder = Path(str(device_folder.create(shared.Base(self.home, "test"), "ExampleBrand", "ExampleBrand Tab 9")["folder"]))
        self.assertIn("ExampleBrand Tab 9", (folder / "README.txt").read_text())
        self.assertNotIn("ExampleBrand ExampleBrand", (folder / "README.txt").read_text() + (folder / "status.md").read_text())

    def test_create_makes_the_layout_and_never_overwrites(self) -> None:
        folder = self.make()
        self.assertEqual(folder, self.home / "examplebrand-tab-7-hd")
        for sub in ("1-original/report", "1-original/partitions", "1-original/private", "2-research/downloads", "3-work", "4-installed"):
            self.assertTrue((folder / sub).is_dir(), sub)
        for name in ("README.txt", "status.md", "log.md", "2-research/sources.md", "2-research/hardware.md", "2-research/decision.md"):
            content = (folder / name).read_text()
            self.assertIn("ExampleBrand Tab 7 HD", content, name)
            self.assertNotIn("{{", content, name)
        if os.name == "posix":
            self.assertEqual(stat.S_IMODE(folder.stat().st_mode), 0o700)
        (folder / "status.md").write_text("the person's own notes")
        again = device_folder.create(shared.Base(self.home, "test"), "ExampleBrand", "Tab 7 HD")
        self.assertEqual((again["state"], again["made"]), ("already-there", []))
        self.assertEqual((folder / "status.md").read_text(), "the person's own notes")

    def test_log_adds_one_dated_line(self) -> None:
        folder = self.make()
        device_folder.log(folder, "wrote the recovery slot:\nrescue.img, read back equal")
        last = (folder / "log.md").read_text().splitlines()[-1]
        self.assertRegex(last, r"^- \d{4}-\d\d-\d\d \d\d:\d\d [+-]\d{4}  wrote the recovery slot: rescue.img, read back equal$")
        self.assertEqual(device_folder.log(self.home / "nowhere", "x")["state"], "failed")

    def test_seal(self) -> None:
        folder = self.make()
        original = folder / "1-original"
        self.assertEqual(device_folder.seal(folder)["state"], "failed", "an empty backup can't be sealed")
        (original / "partitions/boot.img").write_bytes(b"ANDROID!")
        (original / "private/nvram.img").write_bytes(b"identity")
        (original / "partitions/half.img.part").write_bytes(b"unfinished")
        (original / "SHA256SUMS").write_text(f"{hashlib.sha256(b'ANDROID!').hexdigest()}  partitions/boot.img\n")
        result = device_folder.seal(folder)
        self.assertEqual((result["state"], result["added_to_sums"]), ("sealed", ["private/nvram.img"]))
        self.assertNotIn(".part", (original / "SHA256SUMS").read_text())
        self.assertFalse(os.access(original / "partitions/boot.img", os.W_OK) and os.name == "posix" and os.geteuid() != 0)
        self.assertIn("sealed 1-original", (folder / "log.md").read_text())
        self.assertEqual(device_folder.seal(folder)["state"], "sealed", "sealing twice is fine")
        (original / "partitions/boot.img").chmod(0o644)
        (original / "partitions/boot.img").write_bytes(b"ANDROID?")
        refused = device_folder.seal(folder)
        self.assertEqual((refused["state"], refused["changed"]), ("failed", ["partitions/boot.img"]))
        (original / "private/nvram.img").unlink()
        self.assertEqual(device_folder.seal(folder)["gone"], ["private/nvram.img"])


if __name__ == "__main__":
    unittest.main()
