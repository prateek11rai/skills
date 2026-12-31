#!/usr/bin/env python3
"""Say what this computer has and what state the attached Android device is in.

Usage:
  python3 scripts/doctor.py [--json] [--wait SECONDS] [--show-serial] [--adb PATH] [--base FOLDER]

Reads only: the system, whether adb and fastboot are here, which installers exist, what is on the
USB ports, and what adb and fastboot list. Asking adb for its list starts adb's background
service when it isn't running. From a device that is ready it reads the maker and the model.
Nothing is installed and nothing is changed on a device.

Prints a short report, or with --json one object with the keys computer, adb, fastboot,
installers, revival_folder, usb, adb_devices, fastboot_devices, device, notes, state, serial, next.

state is one of: no-adb, ready, several, unauthorized, offline, no-permissions, recovery,
sideload, bootloader, service-mode, driver-missing, not-listed, not-opened, debugging-off, nothing.

Serial numbers are shown by their last three characters, which every script here accepts as --serial.
--show-serial prints them whole, for a plain adb command while several devices are attached.

--wait SECONDS looks again every two seconds until the state is "ready" or the time is over.

Exit code: 0 when the check ran, whatever it found; 2 for wrong arguments.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import plistlib
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import NamedTuple

sys.dont_write_bytecode = True  # no build leftovers in the skill folder
import _shared as shared  # noqa: E402

# USB vendor numbers of phone and tablet makers. Several also make other things, so a match is a hint.
MAKERS = {
    "18d1": "Google", "04e8": "Samsung", "0bb4": "HTC", "22b8": "Motorola", "12d1": "Huawei", "2717": "Xiaomi",
    "05c6": "Qualcomm", "0e8d": "MediaTek", "0fce": "Sony", "1004": "LG", "2a70": "OnePlus", "22d9": "OPPO",
    "2d95": "vivo", "2a45": "Meizu", "19d2": "ZTE", "0b05": "Asus", "17ef": "Lenovo", "0502": "Acer",
    "1949": "Amazon", "1bbb": "Alcatel or TCL", "2ae5": "Fairphone", "1782": "Unisoc", "1f3a": "Allwinner",
    "2207": "Rockchip", "1b8e": "Amlogic", "0955": "Nvidia", "0421": "Nokia", "2e04": "Nokia (HMD)",
}
SERVICE_MODES = {
    "0e8d:0003": "MediaTek's boot ROM mode",
    "0e8d:2000": "MediaTek's preloader mode",
    "05c6:9008": "Qualcomm's emergency download mode (EDL)",
    "04e8:685d": "Samsung's download mode",
    "1f3a:efe8": "Allwinner's FEL mode",
    "1782:4d00": "Unisoc's download mode",
    "1b8e:c003": "Amlogic's USB burning mode",
}
SYSFS = Path("/sys/bus/usb/devices")
# Not needed to read a device. Building, keeping and publishing a port needs some of them.
EXTRAS = ("git", "gh", "docker", "colima", "podman", "wsl", "llvm-objdump")
ADB_INTERFACE, FASTBOOT_INTERFACE = "ff/42/01", "ff/42/03"
NOT_A_PHONE = ("09", "03", "01", "0e", "0b", "e0/01/01")  # hub, keyboard or mouse, sound, camera, card reader, Bluetooth
INSTALLERS = {
    "macos": [("brew", "Homebrew", "brew install --cask android-platform-tools"), ("port", "MacPorts", "sudo port install android-platform-tools")],
    "windows": [
        ("winget", "winget", "winget install -e --id Google.PlatformTools"),
        ("scoop", "Scoop", "scoop install adb"),
        ("choco", "Chocolatey", "choco install adb"),
    ],
    "linux": [
        ("apt", "apt", "sudo apt install adb fastboot"),
        ("dnf", "dnf", "sudo dnf install android-tools"),
        ("pacman", "pacman", "sudo pacman -S android-tools"),
        ("zypper", "zypper", "sudo zypper install android-tools"),
        ("nix-shell", "nix", "nix-shell -p android-tools"),
    ],
}
WINDOWS_USB = (
    "Get-PnpDevice -PresentOnly | Where-Object { $_.InstanceId -like 'USB\\VID_*' } | "
    "Select-Object InstanceId, FriendlyName, Class, Status | ConvertTo-Json -Compress"
)
ADVICE = {
    "no-adb": "adb is not on this computer. Say what it is, ask, then install it{how}. Without a package manager: Google's zip, by the commands in references/start/computer-setup.md.",
    "ready": "The device answers; the person can put it down. Make its folder: python3 scripts/device_folder.py create --brand \"{brand}\" --model \"{model}\". Then read it: python3 scripts/read_device.py --out DEVICE_FOLDER/1-original/report",
    "several": "More than one device is attached. Unplug the others, or name the one you mean: every script here takes the last characters of its serial number as --serial.",
    "unauthorized": "The device asks on its screen whether to allow this computer. The person unlocks the screen, ticks 'Always allow from this computer' and taps Allow. No question there? Unplug the cable and plug it back in. See references/start/usb-debugging.md.",
    "offline": "The device is connected but doesn't answer yet. Wait a few seconds and look again; then 'adb kill-server' and 'adb devices'; then replug the cable.",
    "no-permissions": "This user may not open the USB device. See 'Linux: permissions' in references/start/computer-setup.md. Don't run adb as root.",
    "recovery": "The device is in its recovery system and answers adb. Reading works here; 'adb reboot' returns to Android.",
    "sideload": "The device waits for a file in its recovery's sideload mode. 'adb reboot' returns to Android.",
    "bootloader": "The device is in its bootloader (fastboot). 'fastboot reboot' returns to Android. If it comes back here, see references/start/when-it-doesnt-start.md. See references/protect/bootloader.md before any other fastboot command.",
    "service-mode": "A device in {what} is attached. That is a factory mode below Android, often shown by a device that can't start. Read references/start/when-it-doesnt-start.md first, and references/research/which-chip.md before any tool touches it.",
    "driver-missing": "Windows sees the device but has no working driver for it ({what}). See 'Windows: drivers' in references/start/computer-setup.md.",
    "not-listed": "{what} offers USB debugging, but adb doesn't list it. Look again after ten seconds. Then 'adb kill-server' and 'adb devices', then replug the cable. The device may ask for permission again after that. See 'When it goes silent' in references/start/computer-setup.md.",
    "not-opened": "{what} is plugged in, but this computer hasn't connected to it yet, so nothing can be said about USB debugging. A Mac laptop asks first: the person clicks Allow at 'Allow accessory to connect?'. Then they unplug the cable, plug it back in, and watch both screens. See 'The computer may ask first' in references/start/computer-setup.md.",
    "debugging-off": "{what} is on USB but doesn't offer debugging. USB debugging is off, or the USB mode hides it. Work through references/start/usb-debugging.md with the person.",
    "nothing": "Nothing that looks like a phone or tablet is on the USB ports. Cable (many only charge), port, and whether the device is on: see 'When the device isn't seen' in references/start/computer-setup.md. After months in a drawer it may be empty: an hour on a wall charger first, see references/start/when-it-doesnt-start.md.",
}


class Usb(NamedTuple):
    vendor: str
    product: str
    name: str
    maker: str
    interfaces: tuple[str, ...]  # class/subclass/protocol, two hex digits each; empty when unknown
    problem: str  # Windows: what has no working driver
    unopened: bool = False  # listed, but the computer hasn't opened any of its functions


class Seen(NamedTuple):
    usb: Usb
    kind: str  # adb, fastboot, service-mode, phone, maybe-phone, other
    note: str


class Scan(NamedTuple):
    method: str
    problem: str
    devices: list[Seen]


class Verdict(NamedTuple):
    state: str
    serial: str
    next: str


def as_text(value: object) -> str:
    return value.strip() if isinstance(value, str) else ""


def hex4(value: object) -> str:
    if isinstance(value, int):
        return f"{value:04x}"
    digits = as_text(value).lower().split()[0] if as_text(value) else ""
    return digits[2:].zfill(4) if digits.startswith("0x") else digits.zfill(4) if digits else ""


def ioreg_interfaces(node: object) -> list[str]:
    """The interfaces below one device, not those of devices behind it (a hub's)."""
    if isinstance(node, list):
        return [found for child in node for found in ioreg_interfaces(child)]
    if not isinstance(node, dict) or node.get("IOObjectClass") == "IOUSBHostDevice":
        return []
    numbers = [node.get(key) for key in ("bInterfaceClass", "bInterfaceSubClass", "bInterfaceProtocol")]
    own = ["/".join(f"{number:02x}" for number in numbers if isinstance(number, int))] if all(isinstance(number, int) for number in numbers) else []
    return own + ioreg_interfaces(node.get("IORegistryEntryChildren", []))


def ioreg_devices(node: object) -> list[Usb]:
    if isinstance(node, list):
        return [found for child in node for found in ioreg_devices(child)]
    if not isinstance(node, dict):
        return []
    children = node.get("IORegistryEntryChildren", [])
    own: list[Usb] = []
    if node.get("IOObjectClass") == "IOUSBHostDevice" and isinstance(node.get("idVendor"), int):
        interfaces = tuple(dict.fromkeys(ioreg_interfaces(children)))
        own = [Usb(hex4(node["idVendor"]), hex4(node.get("idProduct")), as_text(node.get("USB Product Name")), as_text(node.get("USB Vendor Name")), interfaces, "", not interfaces and not node.get("kUSBCurrentConfiguration"))]
    return own + ioreg_devices(children)


def profiler_devices(node: object) -> list[Usb]:
    """system_profiler's tree: macOS 26 names the keys USBDeviceKey…, older ones vendor_id and product_id."""
    if isinstance(node, list):
        return [found for child in node for found in profiler_devices(child)]
    if not isinstance(node, dict):
        return []
    vendor = hex4(node.get("USBDeviceKeyVendorID") or node.get("vendor_id"))
    product = hex4(node.get("USBDeviceKeyProductID") or node.get("product_id"))
    maker = as_text(node.get("USBDeviceKeyVendorName") or node.get("manufacturer"))
    own = [Usb(vendor, product, as_text(node.get("_name")), maker, (), "")] if vendor and product else []
    return own + [found for value in node.values() if isinstance(value, (list, dict)) for found in profiler_devices(value)]


def scan_macos() -> tuple[str, str, list[Usb]]:
    listing = subprocess.run(["ioreg", "-r", "-c", "IOUSBHostDevice", "-l", "-a"], check=False, capture_output=True, timeout=30)
    if listing.stdout.strip():
        try:
            return "ioreg", "", ioreg_devices(plistlib.loads(listing.stdout))
        except (plistlib.InvalidFileException, ValueError):
            pass
    for kind in ("SPUSBHostDataType", "SPUSBDataType"):
        answer = shared.run(["system_profiler", kind, "-json"], limit=60).out
        try:
            found = profiler_devices(json.loads(answer)) if answer.strip() else []
        except ValueError:
            found = []
        if found:
            return "system_profiler", "", found
    return "ioreg", "", []


def read_first(path: Path) -> str:
    try:
        return path.read_text(errors="replace").strip()
    except OSError:
        return ""


def scan_linux(root: Path) -> tuple[str, str, list[Usb]]:
    if not root.is_dir():
        return "sysfs", f"{root} is not there", []
    found: list[Usb] = []
    for folder in sorted(root.iterdir()):
        vendor = read_first(folder / "idVendor").lower()
        if not vendor or vendor == "1d6b":  # the computer's own root hubs
            continue
        beside = sorted(root.glob(folder.name + ":*"))
        triples = ["/".join(read_first(one / key).lower() for key in ("bInterfaceClass", "bInterfaceSubClass", "bInterfaceProtocol")) for one in beside]
        interfaces = tuple(dict.fromkeys(triple for triple in triples if len(triple) == 8))
        found.append(Usb(vendor, read_first(folder / "idProduct").lower(), read_first(folder / "product"), read_first(folder / "manufacturer"), interfaces, "", not interfaces and read_first(folder / "bConfigurationValue") in ("", "0")))
    return "sysfs", "", found


def windows_devices(listing: str) -> list[Usb]:
    """Windows lists a device and each of its functions as separate entries; put them together again."""
    try:
        loaded = json.loads(listing) if listing.strip() else []
    except ValueError:
        return []
    entries = loaded if isinstance(loaded, list) else [loaded]
    grouped: dict[str, list[dict[str, str]]] = {}
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        instance = as_text(entry.get("InstanceId")).upper()
        if "VID_" not in instance or "PID_" not in instance:
            continue
        key = instance.split("VID_", 1)[1][:4].lower() + ":" + instance.split("PID_", 1)[1][:4].lower()
        grouped.setdefault(key, []).append({name: as_text(entry.get(name)) for name in ("FriendlyName", "Class", "Status")})
    found: list[Usb] = []
    for key, parts in grouped.items():
        classes = {part["Class"].lower() for part in parts}
        broken = [part["FriendlyName"] or "unnamed" for part in parts if part["Status"] not in ("OK", "")]
        interfaces = (ADB_INTERFACE,) if "androidusbdeviceclass" in classes else ("06/01/01",) if "wpd" in classes else ()
        names = [part["FriendlyName"] for part in parts if part["FriendlyName"]]
        found.append(Usb(key[:4], key[5:], names[0] if names else "", "", interfaces, ", ".join(broken)))
    return found


def scan_windows() -> tuple[str, str, list[Usb]]:
    answer = shared.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", WINDOWS_USB], limit=60)
    if answer.code is None:
        return "Get-PnpDevice", answer.err, []
    return "Get-PnpDevice", "", windows_devices(answer.out)


def classify(usb: Usb) -> Seen:
    number = f"{usb.vendor}:{usb.product}"
    maker = MAKERS.get(usb.vendor, "")
    if ADB_INTERFACE in usb.interfaces:
        return Seen(usb, "adb", "offers USB debugging")
    if FASTBOOT_INTERFACE in usb.interfaces:
        return Seen(usb, "fastboot", "is in its bootloader (fastboot)")
    if number in SERVICE_MODES:
        return Seen(usb, "service-mode", "looks like " + SERVICE_MODES[number])
    if usb.vendor == "2207" and int(usb.product, 16) >= 0x2800:
        return Seen(usb, "service-mode", "looks like Rockchip's loader or mask ROM mode")
    if not maker:
        return Seen(usb, "other", "")
    if usb.unopened:
        return Seen(usb, "not-opened", f"carries a phone maker's number ({maker}); this computer hasn't connected to it yet")
    if usb.interfaces and all(triple.startswith(NOT_A_PHONE) for triple in usb.interfaces):
        return Seen(usb, "other", "")
    if any(triple.startswith(("06", "ff")) for triple in usb.interfaces):
        return Seen(usb, "phone", f"looks like a phone or tablet ({maker}) without USB debugging")
    return Seen(usb, "maybe-phone", f"carries a phone maker's number ({maker}); it may be the device, without USB debugging")


def scan_usb(sysfs: Path) -> Scan:
    name = "linux" if sysfs != SYSFS else shared.system_name()  # another folder is a simulated computer
    try:
        method, problem, found = scan_macos() if name == "macos" else scan_windows() if name == "windows" else scan_linux(sysfs)
    except (OSError, subprocess.SubprocessError) as trouble:
        return Scan("", str(trouble), [])
    unique = list(dict.fromkeys(found))
    return Scan(method, problem, [classify(usb) for usb in unique])


def label(seen: Seen) -> str:
    words = shared.full_name(seen.usb.maker, seen.usb.name)
    return f"{words} ({seen.usb.vendor}:{seen.usb.product})" if words else f"The device {seen.usb.vendor}:{seen.usb.product}"


def fastboot_devices(fastboot: str) -> list[shared.Device]:
    if not fastboot:
        return []
    found: list[shared.Device] = []
    for line in shared.run([fastboot, "devices"], limit=15).out.splitlines():
        words = line.split()
        if len(words) >= 2 and words[-1].startswith("fastboot"):
            state = "no permissions" if line.startswith("no permissions") or "?" in words[0] else "bootloader"
            found.append(shared.Device(words[0], state, {}))
    return found


def decide(adb: str, listed: list[shared.Device], in_fastboot: list[shared.Device], scan: Scan, how: str, brand: str = "BRAND", model: str = "MODEL") -> Verdict:
    if not adb:
        return Verdict("no-adb", "", ADVICE["no-adb"].format(how=how))
    real = [device for device in listed if not device.serial.startswith("emulator-")] + in_fastboot
    if len(real) > 1:
        return Verdict("several", "", ADVICE["several"])
    if real:
        named = {"device": "ready", "no permissions": "no-permissions", "rescue": "sideload"}.get(real[0].state, real[0].state)
        state = named if named in ("ready", "unauthorized", "no-permissions", "recovery", "sideload", "bootloader") else "offline"
        return Verdict(state, real[0].serial, ADVICE[state].format(brand=brand, model=model))
    by_kind = {seen.kind: seen for seen in reversed(scan.devices)}
    broken = [seen for seen in scan.devices if seen.usb.problem and seen.kind != "other"]
    if "service-mode" in by_kind:
        return Verdict("service-mode", "", ADVICE["service-mode"].format(what=by_kind["service-mode"].note.replace("looks like ", "")))
    if broken:
        return Verdict("driver-missing", "", ADVICE["driver-missing"].format(what=broken[0].usb.problem))
    for kind, state in (("adb", "not-listed"), ("fastboot", "not-listed"), ("phone", "debugging-off"), ("not-opened", "not-opened"), ("maybe-phone", "debugging-off")):
        if kind in by_kind:
            return Verdict(state, "", ADVICE[state].format(what=label(by_kind[kind])))
    unseen = f" The USB ports couldn't be read ({scan.problem})." if scan.problem else ""
    return Verdict("nothing", "", ADVICE["nothing"] + unseen)


def system_version() -> str:
    name = shared.system_name()
    if name == "macos":
        return platform.mac_ver()[0]
    if name == "linux":
        for line in read_first(Path("/etc/os-release")).splitlines():
            if line.startswith("PRETTY_NAME="):
                return line.split("=", 1)[1].strip('"')
    return platform.release()


def as_shown(serial: str, whole: bool) -> str:
    return serial if whole else shared.short(serial)


def check(adb_given: str | None, base_given: str | None, sysfs: Path, whole: bool = False) -> dict[str, shared.Json]:
    base = shared.revival_base(base_given)
    adb = shared.find_tool("adb", adb_given, base.path)
    fastboot = shared.find_tool("fastboot", adb_given, base.path)
    installers = [(title, command) for program, title, command in INSTALLERS.get(shared.system_name(), []) if shutil.which(program)]
    listed, trouble = shared.adb_devices(adb.path) if adb.path else ([], "")
    in_fastboot = fastboot_devices(fastboot.path)
    scan = scan_usb(sysfs)
    how = f" with {installers[0][0]}: {installers[0][1]}" if installers else ""
    verdict = decide(adb.path, listed, in_fastboot, scan, how)
    brand = model = ""
    if verdict.state == "ready":
        brand = shared.shell(adb.path, verdict.serial, "getprop ro.product.brand").strip()
        model = shared.shell(adb.path, verdict.serial, "getprop ro.product.model").strip()
        verdict = decide(adb.path, listed, in_fastboot, scan, how, brand or "BRAND", model or "MODEL")
    notes: list[shared.Json] = []
    if adb_given and not adb.path:
        notes.append(f"No adb at the given path {adb_given}.")
    if trouble:
        notes.append(f"adb gave no list: {trouble}")
    if adb.path and not fastboot.path:
        notes.append("fastboot is missing. Most devices need it for bootloader work (Samsung doesn't use it).")
    if any(device.serial.startswith("emulator-") for device in listed):
        notes.append("An emulator is listed by adb and was left out.")
    return {
        "computer": {"system": shared.system_name(), "version": system_version(), "machine": platform.machine(), "python": platform.python_version()},
        "adb": {"path": adb.path, "source": adb.source, "version": shared.tool_version(adb.path) if adb.path else ""},
        "fastboot": {"path": fastboot.path, "source": fastboot.source, "version": shared.tool_version(fastboot.path) if fastboot.path else ""},
        "installers": [{"name": title, "command": command} for title, command in installers],
        "extras": [name for name in EXTRAS if shutil.which(name)],
        "revival_folder": {"path": str(base.path), "why": base.why},
        "usb": {
            "method": scan.method,
            "problem": scan.problem,
            "devices": [
                {"number": f"{seen.usb.vendor}:{seen.usb.product}", "name": seen.usb.name, "maker": seen.usb.maker, "kind": seen.kind, "note": seen.note, "driver_problem": seen.usb.problem}
                for seen in scan.devices
                if seen.kind != "other"
            ],
            "others": sum(1 for seen in scan.devices if seen.kind == "other"),
        },
        "adb_devices": [{"serial": as_shown(device.serial, whole), "state": device.state, "model": device.details.get("model", ""), "device": device.details.get("device", "")} for device in listed],
        "fastboot_devices": [{"serial": as_shown(device.serial, whole), "state": device.state} for device in in_fastboot],
        "device": {"brand": brand, "model": model},
        "notes": notes,
        "state": verdict.state,
        "serial": as_shown(verdict.serial, whole),
        "next": verdict.next,
    }


def lines_of(found: shared.Json, empty: str, keys: tuple[str, ...]) -> list[str]:
    rows = [row for row in found if isinstance(row, dict)] if isinstance(found, list) else []
    return ["  ".join(str(row.get(key, "")) for key in keys if row.get(key)) for row in rows] or [empty]


def tool_line(found: shared.Json) -> str:
    tool = found if isinstance(found, dict) else {}
    return f"{tool.get('version') or 'version unknown'}, {tool.get('path')} ({tool.get('source')})" if tool.get("path") else "not found"


def report(result: dict[str, shared.Json]) -> str:
    computer = result["computer"] if isinstance(result["computer"], dict) else {}
    usb = result["usb"] if isinstance(result["usb"], dict) else {}
    folder = result["revival_folder"] if isinstance(result["revival_folder"], dict) else {}
    rows: list[tuple[str, list[str]]] = [
        ("Computer", [f"{computer.get('system')} {computer.get('version')} ({computer.get('machine')}), Python {computer.get('python')}"]),
        ("adb", [tool_line(result["adb"])]),
        ("fastboot", [tool_line(result["fastboot"])]),
        ("Installers", [line.replace("  ", ": ", 1) for line in lines_of(result["installers"], "none found", ("name", "command"))]),
        ("Also here", [", ".join(map(str, result["extras"])) if isinstance(result["extras"], list) and result["extras"] else "none of " + ", ".join(EXTRAS)]),
        ("Folder", [f"{folder.get('path')} ({folder.get('why')})"]),
        ("USB", lines_of(usb.get("devices"), f"no phone or tablet seen ({usb.get('others')} other devices)", ("number", "maker", "name", "note"))),
        ("adb lists", lines_of(result["adb_devices"], "nothing", ("serial", "state", "model"))),
        ("fastboot", lines_of(result["fastboot_devices"], "nothing", ("serial", "state"))),
        ("Device", [shared.full_name(*(str(word) for word in result["device"].values()))] if isinstance(result["device"], dict) and any(result["device"].values()) else []),
        ("Notes", [str(note) for note in result["notes"]] if isinstance(result["notes"], list) else []),
        ("State", [str(result["state"])]),
        ("Next", [str(result["next"])]),
    ]
    return "\n".join(f"{title if index == 0 else '':<12}{line}" for title, lines in rows for index, line in enumerate(lines))


def main() -> int:
    parser = argparse.ArgumentParser(description="Say what this computer has and what state the attached Android device is in. Changes nothing.")
    parser.add_argument("--json", action="store_true", help="print one JSON object instead of the report")
    parser.add_argument("--wait", type=float, default=0, metavar="SECONDS", help="look again every two seconds until the device is ready or the time is over")
    parser.add_argument("--show-serial", action="store_true", help="print serial numbers whole; keep them out of chats and files")
    parser.add_argument("--adb", metavar="PATH", help="the adb program to use, when it isn't in PATH")
    parser.add_argument("--base", metavar="FOLDER", help="the revival folder, when it isn't the default")
    parser.add_argument("--sysfs", default=os.environ.get("ANDROID_REVIVAL_SYSFS", str(SYSFS)), help=argparse.SUPPRESS)
    args = parser.parse_args()
    until = time.monotonic() + args.wait
    result = check(args.adb, args.base, Path(args.sysfs), args.show_serial)
    while result["state"] != "ready" and time.monotonic() < until:
        time.sleep(2)
        result = check(args.adb, args.base, Path(args.sysfs), args.show_serial)
    print(json.dumps(result, indent=2) if args.json else report(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
