"""The device report: what it finds on two made-up devices, and what it must keep out of the summary."""
from __future__ import annotations

import gzip
import json
import os
import tempfile
import unittest
from pathlib import Path

import helpers


def part(summary: dict[str, object], key: str) -> dict[str, object]:
    found = summary[key]
    assert isinstance(found, dict), key
    return found


class ReportTest(unittest.TestCase):
    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory()
        self.home = Path(self.scratch.name)
        self.out = self.home / "report"

    def tearDown(self) -> None:
        self.scratch.cleanup()

    def read(self, kind: str, more_answers: dict[str, str] | None = None, **changes: helpers.Setting) -> dict[str, object]:
        env = helpers.make_device(self.home / "device", kind, more_answers, **changes)
        done = helpers.run_script("read_device.py", "--adb", str(helpers.FAKE), "--out", str(self.out), "--json", env=env)
        self.assertEqual(done.returncode, 0, done.stderr)
        loaded: dict[str, object] = json.loads(done.stdout)
        self.assertEqual(loaded, json.loads((self.out / "summary.json").read_text()))
        return loaded

    def findings(self, summary: dict[str, object]) -> str:
        return json.dumps(summary["notes"])

    def test_old_mediatek_tablet(self) -> None:
        summary = self.read("old")
        self.assertEqual(part(summary, "identity")["model"], "Tab 7 HD")
        self.assertEqual((part(summary, "android")["version"], part(summary, "android")["sdk"]), ("4.2.2", 17))
        chip = part(summary, "chip")
        self.assertEqual((chip["family"], chip["cores"], chip["bits"]), ("MediaTek", 2, 32))
        self.assertEqual(part(summary, "kernel")["version"], "3.4.67")
        self.assertEqual(part(summary, "memory")["ram_mb"], 961)
        self.assertEqual(part(summary, "screen"), {"size": "1024x600", "density": "160"}, "Android 4.2 has no wm; the window manager's report is used")
        self.assertEqual(part(summary, "battery")["millivolts"], 3900)
        self.assertEqual(part(summary, "lock")["state"], "not stated by this Android")
        storage = part(summary, "storage")
        self.assertEqual(storage["layout_from"], "/proc/dumchar_info")
        self.assertIn("nvram", json.dumps(storage["areas"]))
        self.assertEqual(part(summary, "parts")["i2c"], ["gslX680", "mma8452"])
        self.assertEqual(part(summary, "parts")["input"], ["mtk-tpd", "mtk-kpd"])
        self.assertIn("test keys", self.findings(summary))
        self.assertIn("32-bit", self.findings(summary))
        self.assertIn("wm-size", json.dumps(summary["unanswered"]))
        self.assertNotIn(b"\r", (self.out / "raw/getprop.txt").read_bytes().replace(b"\r\n", b"\n") if os.name == "nt" else (self.out / "raw/getprop.txt").read_bytes(), "old Android's line ends are cleaned")

    def test_names_and_sizes_from_the_emmc_list(self) -> None:
        listing = 'partno:    start_sect   nr_sects  partition_name\nemmc_p1: 00000400 00001800 "proinfo"\nemmc_p3: 00003800 00000800 "boot"\n'
        summary = self.read("old", {"cat /proc/emmc": listing, "cat /proc/dumchar_info": "", "cat /sys/devices/system/cpu/possible": "0-7\n"})
        self.assertEqual(part(summary, "storage")["layout_from"], "/proc/emmc")
        self.assertIn("proinfo", json.dumps(part(summary, "storage")["areas"]))
        self.assertEqual(part(summary, "chip")["cores"], 8, "sleeping cores are missing in cpuinfo")

    def test_no_layout_is_said_in_words(self) -> None:
        self.read("old", {"cat /proc/dumchar_info": ""})
        self.assertIn("not readable without root", (self.out / "summary.md").read_text())

    def test_two_batteries_the_first_is_the_real_one(self) -> None:
        summary = self.read("old", {"dumpsys battery": "Current Battery Service state:\n  level: 64\n  voltage: 3900\n  level: 0\n  voltage: 0\n"})
        self.assertEqual((part(summary, "battery")["level"], part(summary, "battery")["millivolts"]), (64, 3900))

    def test_newer_qualcomm_phone(self) -> None:
        summary = self.read("new")
        self.assertEqual(part(summary, "chip")["family"], "Qualcomm")
        self.assertEqual(part(summary, "chip")["bits"], 64)
        self.assertEqual(part(summary, "lock")["state"], "locked")
        self.assertEqual(part(summary, "storage")["layout_from"], "by-name links")
        self.assertEqual(part(summary, "access")["selinux"], "Enforcing")
        self.assertEqual(part(summary, "screen")["size"], "1080x1920")
        for words in ("Treble", "locked", "OEM unlocking"):
            self.assertIn(words, self.findings(summary))
        self.assertNotIn("test keys", self.findings(summary))

    def test_private_things_stay_in_the_raw_folder(self) -> None:
        self.read("old")
        for name in ("summary.json", "summary.md"):
            content = (self.out / name).read_text()
            for private in (helpers.SERIAL, helpers.OPERATOR, helpers.PERSONAL_APP, "buildhost"):
                self.assertNotIn(private, content, f"{private} in {name}")
        self.assertIn(helpers.SERIAL, (self.out / "raw/getprop.txt").read_text())
        self.assertIn("No serial numbers", (self.out / "summary.md").read_text())

    def test_root_and_su_are_seen_but_su_is_never_run(self) -> None:
        listing = "-rwsr-sr-x root     root        75348 2014-01-01 00:00 su\nlrwxrwxrwx root root 2014-01-01 00:00 /system/bin/su -> /system/xbin/su\n"
        su_places = "ls -l /system/bin/su /system/xbin/su /sbin/su /su/bin/su /system/sbin/su /debug_ramdisk/su /sbin/.magisk 2>/dev/null"
        summary = self.read("old", {su_places: listing}, su="c")
        self.assertIn("/system/bin/su", json.dumps(part(summary, "access")["su_files"]))
        self.assertEqual(part(summary, "access")["adb_uid"], 2000)
        self.assertIn("looks rooted", self.findings(summary))

    def test_kernel_configuration_is_saved_when_the_device_has_it(self) -> None:
        (self.home / "device").mkdir()
        (self.home / "device/config.gz").write_bytes(gzip.compress(b"CONFIG_ARCH_MT6582=y\n"))
        summary = self.read("old", {"ls -l /proc/config.gz": "-r--r--r-- root root 0 2014-01-01 00:00 config.gz\n"}, files={"/proc/config.gz": "config.gz"})
        self.assertIs(part(summary, "kernel")["config_saved"], True)
        self.assertEqual((self.out / "raw/kernel-config.txt").read_text(), "CONFIG_ARCH_MT6582=y\n")

    def test_a_device_that_is_not_ready_is_a_stop(self) -> None:
        env = helpers.make_device(self.home / "device", "new", state="unauthorized")
        done = helpers.run_script("read_device.py", "--adb", str(helpers.FAKE), "--out", str(self.out), env=env)
        self.assertEqual(done.returncode, 3)
        self.assertIn("unauthorized", done.stderr)
        self.assertFalse(self.out.exists())

    def test_chip_families(self) -> None:
        import sys

        sys.path.insert(0, str(helpers.SCRIPTS))
        import read_device

        cases = {
            "MediaTek": ["MT6582"], "Qualcomm": ["msm8916"], "Samsung Exynos": ["universal5420"], "Unisoc (Spreadtrum)": ["sc8830"],
            "Allwinner": ["sun8i"], "Rockchip": ["rk3066"], "HiSilicon Kirin": ["hi6250"], "Intel": ["clovertrail"],
            "Amlogic": ["amlogic"], "Nvidia Tegra": ["tegra3"], "Broadcom": ["bcm21553"], "Texas Instruments OMAP": ["omap4"],
            "not recognised": ["somethingelse"],
        }  # fmt: skip
        for family, names in cases.items():
            self.assertEqual(read_device.chip_family(names)[0], family)
        self.assertEqual(read_device.chip_family(["tab7hd", "qcom"])[0], "Qualcomm", "a later name decides when the first says nothing")


if __name__ == "__main__":
    unittest.main()
