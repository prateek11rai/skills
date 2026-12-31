"""The computer check: reading the three systems' USB lists, telling devices apart, and naming the state."""
from __future__ import annotations

import json
import plistlib
import sys
import tempfile
import unittest
from pathlib import Path

import helpers

sys.path.insert(0, str(helpers.SCRIPTS))
import _shared as shared
import doctor

ADB, FASTBOOT, FILES, DISK, HUB, KEYS, BLUETOOTH = "ff/42/01", "ff/42/03", "06/01/01", "08/06/50", "09/00/01", "03/01/01", "e0/01/01"


def usb(number: str, *interfaces: str, problem: str = "", unopened: bool = False) -> doctor.Usb:
    return doctor.Usb(number[:4], number[5:], "name", "maker", interfaces, problem, unopened)


def scan(*devices: doctor.Usb) -> doctor.Scan:
    return doctor.Scan("test", "", [doctor.classify(device) for device in devices])


def listed(*states: str) -> list[shared.Device]:
    return [shared.Device(f"SERIAL{index}", state, {}) for index, state in enumerate(states)]


class TellingDevicesApart(unittest.TestCase):
    def test_kinds(self) -> None:
        cases = {
            "an Android device with debugging on": (usb("18d1:4ee7", ADB), "adb"),
            "debugging on a maker this list doesn't know": (usb("abcd:0001", FILES, ADB), "adb"),
            "a bootloader": (usb("18d1:4ee0", FASTBOOT), "fastboot"),
            "MediaTek boot ROM": (usb("0e8d:0003", "0a/00/00"), "service-mode"),
            "Qualcomm emergency download": (usb("05c6:9008", "ff/ff/ff"), "service-mode"),
            "Rockchip loader": (usb("2207:330c", "ff/06/05"), "service-mode"),
            "a Rockchip tablet in Android": (usb("2207:0006", ADB), "adb"),
            "a phone sharing files only": (usb("04e8:6860", FILES), "phone"),
            "a phone maker's disk": (usb("04e8:61f5", DISK), "maybe-phone"),
            "a phone maker's number on Windows, nothing else known": (usb("22b8:2e81"), "maybe-phone"),
            "a phone the computer hasn't connected to yet": (usb("17ef:7883", unopened=True), "not-opened"),
            "an unopened thing from another maker": (usb("0781:5581", unopened=True), "other"),
            "a laptop's MediaTek Bluetooth": (usb("0e8d:0616", BLUETOOTH), "other"),
            "a Lenovo keyboard": (usb("17ef:6047", KEYS), "other"),
            "a hub": (usb("0bda:5411", HUB), "other"),
            "a disk from another maker": (usb("0781:5581", DISK), "other"),
        }
        for what, (device, kind) in cases.items():
            self.assertEqual(doctor.classify(device).kind, kind, what)


class ReadingUsbLists(unittest.TestCase):
    def test_macos_ioreg(self) -> None:
        phone = {
            "IOObjectClass": "IOUSBHostDevice",
            "idVendor": 0x18D1,
            "idProduct": 0x4EE7,
            "USB Product Name": "Tab",
            "USB Vendor Name": "Example",
            "USB Serial Number": helpers.SERIAL,
            "IORegistryEntryChildren": [
                {"IOObjectClass": "IOUSBHostInterface", "idVendor": 0x18D1, "bInterfaceClass": 255, "bInterfaceSubClass": 66, "bInterfaceProtocol": 1, "IORegistryEntryChildren": [{"bInterfaceClass": 255}]},
            ],
        }
        hub = {
            "IOObjectClass": "IOUSBHostDevice",
            "idVendor": 0x0BDA,
            "idProduct": 0x5411,
            "USB Product Name": "Hub",
            "IORegistryEntryChildren": [{"IOObjectClass": "IOUSBHostInterface", "bInterfaceClass": 9, "bInterfaceSubClass": 0, "bInterfaceProtocol": 1}, {"IOObjectClass": "AppleUSBHubPort", "IORegistryEntryChildren": [phone]}],
        }
        found = doctor.ioreg_devices(plistlib.loads(plistlib.dumps([hub])))
        self.assertEqual([(one.vendor, one.product, one.interfaces) for one in found], [("0bda", "5411", ("09/00/01",)), ("18d1", "4ee7", (ADB,))])
        self.assertNotIn(helpers.SERIAL, json.dumps(found))

    def test_macos_before_allow_accessory(self) -> None:
        waiting = {"IOObjectClass": "IOUSBHostDevice", "idVendor": 0x17EF, "idProduct": 0x7883, "USB Product Name": "Phone"}
        self.assertTrue(doctor.ioreg_devices([waiting])[0].unopened)
        self.assertFalse(doctor.ioreg_devices([{**waiting, "kUSBCurrentConfiguration": 1}])[0].unopened)

    def test_macos_system_profiler_old_and_new_keys(self) -> None:
        new = {"SPUSBHostDataType": [{"_name": "USB 3.1 Bus", "_items": [{"_name": "Tab", "USBDeviceKeyVendorID": "0x18d1", "USBDeviceKeyProductID": "0x4ee7", "USBDeviceKeyVendorName": "Example"}]}]}
        old = {"SPUSBDataType": [{"_name": "USB31Bus", "_items": [{"_name": "Tab", "vendor_id": "0x18d1  (Google Inc.)", "product_id": "0x4ee7", "manufacturer": "Example"}]}]}
        for tree in (new, old):
            found = doctor.profiler_devices(tree)
            self.assertEqual([(one.vendor, one.product, one.name, one.maker) for one in found], [("18d1", "4ee7", "Tab", "Example")])

    def test_linux_sysfs(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            files = {
                "usb1/idVendor": "1d6b", "usb1/idProduct": "0002",
                "1-2/idVendor": "18d1", "1-2/idProduct": "4ee7", "1-2/product": "Tab", "1-2/manufacturer": "Example", "1-2/serial": helpers.SERIAL,
                "1-2:1.0/bInterfaceClass": "06", "1-2:1.0/bInterfaceSubClass": "01", "1-2:1.0/bInterfaceProtocol": "01",
                "1-2:1.1/bInterfaceClass": "ff", "1-2:1.1/bInterfaceSubClass": "42", "1-2:1.1/bInterfaceProtocol": "01",
            }  # fmt: skip
            for name, content in files.items():
                (root / name).parent.mkdir(exist_ok=True)
                (root / name).write_text(content + "\n")
            _method, problem, found = doctor.scan_linux(root)
            (root / "1-2:1.0/bInterfaceClass").unlink()
            (root / "1-2:1.1/bInterfaceClass").unlink()
            unopened = doctor.scan_linux(root)[2]
            (root / "1-2/bConfigurationValue").write_text("1\n")
            opened = doctor.scan_linux(root)[2]
        self.assertEqual((problem, found), ("", [doctor.Usb("18d1", "4ee7", "Tab", "Example", (FILES, ADB), "")]))
        self.assertEqual([one.unopened for one in unopened + opened], [True, False], "a locked computer may refuse a new device")
        self.assertEqual(doctor.scan_linux(Path("/nonexistent/usb"))[2], [])

    def test_windows_list(self) -> None:
        entries = [
            {"InstanceId": "USB\\VID_18D1&PID_4EE7\\" + helpers.SERIAL, "FriendlyName": "USB Composite Device", "Class": "USB", "Status": "OK"},
            {"InstanceId": "USB\\VID_18D1&PID_4EE7&MI_01\\7&1&0&0001", "FriendlyName": "ADB Interface", "Class": None, "Status": "Error"},
            {"InstanceId": "USB\\VID_04E8&PID_6860&MI_00\\7&2", "FriendlyName": "Galaxy", "Class": "WPD", "Status": "OK"},
        ]
        found = {one.vendor: one for one in doctor.windows_devices(json.dumps(entries))}
        self.assertEqual(found["18d1"].problem, "ADB Interface")
        self.assertEqual(doctor.classify(found["04e8"]).kind, "phone")
        self.assertEqual(len(doctor.windows_devices(json.dumps(entries[0]))), 1, "PowerShell gives one object, not a list, for one device")
        self.assertEqual(doctor.windows_devices("not json"), [])


class NamingTheState(unittest.TestCase):
    def state(self, adb: str, on_adb: list[shared.Device], in_fastboot: list[shared.Device], seen: doctor.Scan) -> str:
        verdict = doctor.decide(adb, on_adb, in_fastboot, seen, "")
        self.assertTrue(verdict.next, "every state says what to do next")
        self.assertNotIn("{", verdict.next)
        return verdict.state

    def test_states(self) -> None:
        nothing = scan(usb("0bda:5411", HUB))
        cases = {
            "no-adb": ("", [], [], scan(usb("18d1:4ee7", ADB))),
            "ready": ("adb", listed("device"), [], nothing),
            "unauthorized": ("adb", listed("unauthorized"), [], nothing),
            "offline": ("adb", listed("offline"), [], nothing),
            "no-permissions": ("adb", listed("no permissions"), [], nothing),
            "recovery": ("adb", listed("recovery"), [], nothing),
            "sideload": ("adb", listed("sideload"), [], nothing),
            "several": ("adb", listed("device", "device"), [], nothing),
            "bootloader": ("adb", [], listed("bootloader"), nothing),
            "service-mode": ("adb", [], [], scan(usb("0e8d:2000", "0a/00/00"))),
            "driver-missing": ("adb", [], [], scan(usb("18d1:4ee7", problem="ADB Interface"))),
            "not-listed": ("adb", [], [], scan(usb("18d1:4ee7", ADB))),
            "debugging-off": ("adb", [], [], scan(usb("04e8:6860", FILES))),
            "not-opened": ("adb", [], [], scan(usb("17ef:7883", unopened=True))),
            "nothing": ("adb", [], [], nothing),
        }
        for wanted, (adb, on_adb, in_fastboot, seen) in cases.items():
            self.assertEqual(self.state(adb, on_adb, in_fastboot, seen), wanted)
        self.assertEqual(set(cases), set(doctor.ADVICE), "every state has a case here")

    def test_an_emulator_is_not_the_device(self) -> None:
        emulator = [shared.Device("emulator-5554", "device", {})]
        self.assertEqual(self.state("adb", emulator, [], scan()), "nothing")
        self.assertEqual(self.state("adb", emulator + listed("device"), [], scan()), "ready")

    def test_a_listed_device_wins_over_usb_guesses(self) -> None:
        self.assertEqual(self.state("adb", listed("unauthorized"), [], scan(usb("18d1:4ee7", ADB))), "unauthorized")


class WholeRun(unittest.TestCase):
    def run_doctor(self, *more: str, **changes: helpers.Setting) -> dict[str, object]:
        with tempfile.TemporaryDirectory() as scratch:
            env = helpers.make_device(Path(scratch) / "device", "old", **changes)
            done = helpers.run_script("doctor.py", "--json", *more, "--adb", str(helpers.FAKE), "--base", scratch, env=env)
        self.assertEqual(done.returncode, 0, done.stderr)
        loaded: dict[str, object] = json.loads(done.stdout)
        return loaded

    def test_ready_names_the_device_and_the_next_commands(self) -> None:
        result = self.run_doctor()
        self.assertEqual((result["state"], result["serial"]), ("ready", "...001"))
        self.assertNotIn(helpers.SERIAL, json.dumps(result), "the whole serial number stays off the screen")
        self.assertEqual(self.run_doctor("--show-serial")["serial"], helpers.SERIAL)
        self.assertEqual(result["device"], {"brand": "ExampleBrand", "model": "Tab 7 HD"})
        self.assertIn('--brand "ExampleBrand" --model "Tab 7 HD"', str(result["next"]))

    def test_waiting_for_the_person(self) -> None:
        result = self.run_doctor(state="unauthorized")
        self.assertEqual(result["state"], "unauthorized")
        self.assertIn("Always allow", str(result["next"]))

    def test_two_devices(self) -> None:
        result = self.run_doctor(devices=[["ONE", "device"], ["TWO", "device"]])
        self.assertEqual(result["state"], "several")


if __name__ == "__main__":
    unittest.main()
