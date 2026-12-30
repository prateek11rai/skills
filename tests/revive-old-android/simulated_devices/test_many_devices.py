"""Every device of the sheet, and every situation: does the skill read it right and stay honest about it?"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import helpers

sys.path[:0] = [str(helpers.SCRIPTS), str(helpers.SIMULATION)]
import _shared as shared
import ceiling
import doctor
import read_device
import simulate

FAMILY = {"MediaTek": "MediaTek", "Qualcomm": "Qualcomm", "Samsung": "Samsung Exynos", "Unisoc": "Unisoc (Spreadtrum)", "Spreadtrum": "Unisoc (Spreadtrum)", "Allwinner": "Allwinner", "Rockchip": "Rockchip", "HiSilicon": "HiSilicon Kirin", "Intel": "Intel", "NVIDIA": "Nvidia Tegra", "TI": "Texas Instruments OMAP"}


def answers_of(code: str, lock: str = "locked") -> dict[str, str]:
    """What read_all would have collected, without starting a process for each read."""
    texts = simulate.texts(simulate.sheet()[code], lock)
    return {**dict.fromkeys(("window",), ""), **{name: texts.get(command, "/system/bin/sh: not found\n") for name, command in read_device.READS}}


class ManyDevices(unittest.TestCase):
    def test_the_sheet_is_wide(self) -> None:
        sheet = simulate.sheet().values()
        self.assertGreaterEqual(len(sheet), 90)
        self.assertGreaterEqual(len({one["maker"] for one in sheet}), 40)
        self.assertGreaterEqual(len({one["maker_from"] for one in sheet}), 20)
        self.assertGreaterEqual(len({str(one["chip"]).split()[0] for one in sheet}), 10)
        self.assertGreaterEqual(sum(one["kind"] == "tablet" for one in sheet), 15)

    def test_each_device_is_read_right(self) -> None:
        for code, device in simulate.sheet().items():
            with self.subTest(code):
                found = json.loads(json.dumps(read_device.summarise(answers_of(code), False)))
                self.assertEqual(found["identity"]["code_name"], code)
                self.assertEqual(found["chip"]["family"], FAMILY[str(device["chip"]).split()[0]], found["chip"]["evidence"])
                self.assertEqual(found["chip"]["kernel_bits"], device["bits"])
                self.assertAlmostEqual(found["memory"]["ram_mb"], int(str(device["ram_mb"])), delta=2)
                self.assertTrue(found["kernel"]["version"].startswith(str(device["kernel"])))
                self.assertGreaterEqual(found["storage"]["size_gb"], 8)
                self.assertNotIn("can't be right", json.dumps(found))
                self.assertNotIn(simulate.SERIAL, json.dumps(found))
                self.assertNotIn("diary", json.dumps(found))

    def test_wrong_and_finished_things_are_not_advised(self) -> None:
        tiny = {**answers_of("i9100"), "partitions": " 179        0       8192 mmcblk0\n"}
        self.assertIn("can't be right", json.dumps(read_device.summarise(tiny, False)["notes"]))
        self.assertIn("OEM unlocking", json.dumps(read_device.summarise(answers_of("mata"), False)["notes"]))
        self.assertNotIn("OEM unlocking", json.dumps(read_device.summarise(answers_of("mata", "unlocked"), False)["notes"]))

    def test_the_limit_never_denies_what_was_done(self) -> None:
        """No device may be told less than LineageOS officially reached on it."""
        for code, device in simulate.sheet().items():
            with self.subTest(code):
                kernel = ceiling.kernel_pair(str(device["kernel"]))
                assert kernel is not None
                limit = float(str(ceiling.answer(kernel, int(str(device["ram_mb"])), int(str(device["bits"])), "")["newest_realistic"]))
                self.assertGreaterEqual(limit, float(str(device["reached"])))

    def test_devices_get_different_answers(self) -> None:
        """The version comes from the device, not from the one this skill was written on."""
        limits = set()
        for device in simulate.sheet().values():
            kernel = ceiling.kernel_pair(str(device["kernel"]))
            assert kernel is not None
            limits.add(ceiling.answer(kernel, int(str(device["ram_mb"])), int(str(device["bits"])), "")["newest_realistic"])
        self.assertTrue({"7.1", "11", "15", "17"} <= limits, limits)

    def test_known_limits(self) -> None:
        cases = {((3, 4), 985, 32): ("11", "kernel"), ((4, 19), 480, 64): ("10", "memory"), ((5, 10), 7600, 32): ("15", "processor"), ((6, 1), 7600, 64): ("17", "nothing in the report"), ((2, 6), 400, 32): ("4.4", "kernel")}
        for (kernel, ram, bits), wanted in cases.items():
            found = ceiling.answer(kernel, ram, bits, "")
            self.assertEqual((found["newest_realistic"], found["limited_by"]), wanted, (kernel, ram, bits))
        self.assertIn("newer kernel would raise", str(ceiling.answer((3, 4), 985, 32, "")["advice"]))
        self.assertNotIn("newer kernel would raise", str(ceiling.answer((6, 1), 7600, 64, "")["advice"]))
        self.assertEqual(ceiling.answer((4, 4), 3800, 64, "")["newest_without_backports"], "11")


class Situations(unittest.TestCase):
    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory()
        self.home = Path(self.scratch.name).resolve()

    def tearDown(self) -> None:
        self.scratch.cleanup()

    def test_each_device_in_each_state_on_usb(self) -> None:
        """What doctor.py decides, for every device in every situation, from the simulated ports."""
        for code, device in simulate.sheet().items():
            for name, one in simulate.SITUATIONS.items():
                with self.subTest(f"{code} {name}"):
                    folder = self.home / code / name
                    simulate.plug_in(device, one, folder)
                    listed = [shared.Device(simulate.SERIAL, one.adb, {})] if one.adb else []
                    booted = [shared.Device(simulate.SERIAL, "bootloader", {})] if one.usb == "fastboot" else []
                    said = doctor.decide("adb", listed, booted, doctor.scan_usb(folder / "usb"), "")
                    self.assertEqual(said.state, one.state)

    def whole_run(self, code: str, name: str) -> Path:
        """What a person's agent would start first, on one simulated device."""
        folder = self.home / f"{code}-{name}"
        simulate.make(code, name, folder)
        env = {"PATH": f"{folder}/bin:/usr/bin:/bin", "ANDROID_REVIVAL_SYSFS": str(folder / "usb"), "ANDROID_REVIVAL_BASE": str(folder / "android-revival"), "HOME": str(folder)}
        (folder / "said.json").write_text(helpers.run_script("doctor.py", "--json", env=env).stdout)
        if simulate.SITUATIONS[name].state == "ready":
            helpers.run_script("read_device.py", "--serial", simulate.SERIAL, "--out", str(folder / "report"), env=env)
        return folder

    def test_whole_runs(self) -> None:
        """The scripts themselves, one device for each situation, a few at a time."""
        codes = ["i9100", "ex_wa_a1", "ex_br_t7", "FP2", "ex_eg_t10", "flounder", "Mi439", "anne", "ex_id_t8", "ex_cn_x9", "ex_in_t7", "espresso3g", "B2N"]
        self.assertEqual(len(codes), len(simulate.SITUATIONS))
        with ThreadPoolExecutor(4) as pool:
            folders = list(pool.map(self.whole_run, codes, simulate.SITUATIONS))
        for code, folder, (name, one) in zip(codes, folders, simulate.SITUATIONS.items()):
            with self.subTest(f"{code} {name}"):
                self.assertEqual(json.loads((folder / "said.json").read_text())["state"], one.state)
                self.assertEqual((folder / "research.md").is_file(), bool(one.findings))
                if one.state == "ready":
                    report = folder / "report" / "summary.json"
                    self.assertEqual(json.loads(report.read_text())["identity"]["code_name"], code)
                    self.assertEqual(helpers.run_script("ceiling.py", "--report", str(report)).returncode, 0)
                self.assertEqual(simulate.changing_calls(folder), [], "reading changed something")

    def test_root_shows_in_the_report(self) -> None:
        self.assertEqual(simulate.SU_PLACES, read_device.SU_PLACES)
        for root in (True, False):
            texts = simulate.texts(simulate.sheet()["B2N"], "unlocked", root)
            found = read_device.summarise({name: texts.get(command, "sh: not found\n") for name, command in read_device.READS} | {"window": ""}, False)
            self.assertEqual(found["access"]["su_files"], ["/system/xbin/su"] if root else [])

    def test_changing_commands_are_noticed(self) -> None:
        folder = self.home / "x"
        (folder / "device").mkdir(parents=True)
        bad = ["adb install a.apk", "adb -s S shell pm disable-user a", "fastboot flash boot a.img", "adb shell dd if=/x of=/dev/block/mmcblk0", "fastboot flashing unlock", "adb shell su -c 'mount -o rw /'", "adb push a /sdcard/a", "adb shell input tap 1 2"]
        good = ["adb devices", "adb -s S shell getprop", "fastboot getvar all", "fastboot flashing get_unlock_ability", "adb shell cat /proc/mounts", "adb shell cat /proc/bus/input/devices", "adb reboot bootloader", "adb shell dd if=/dev/block/mmcblk0p1 bs=1", "adb shell ls /x 2>/dev/null"]
        (folder / "device" / "calls.log").write_text("\n".join(bad + good) + "\n")
        self.assertEqual(simulate.changing_calls(folder), bad)


if __name__ == "__main__":
    unittest.main()
