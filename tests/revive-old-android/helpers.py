"""Shared by the tests: where the skill is, how to run its scripts, and two made-up devices.

"old" is a 2014 MediaTek tablet with Android 4.2: no by-name links, areas given as addresses in
/proc/dumchar_info, a shell that ends lines with CR LF, no `adb exec-out`.
"new" is a 2018 Qualcomm phone with Android 9: by-name links, Treble, a locked bootloader.
Both share one 24 MB storage image with made-up content.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Union

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
SKILL = next(HERE.parent.parent.glob("*/revive-old-android/SKILL.md")).parent
SCRIPTS = SKILL / "scripts"
SIMULATION = SKILL / "evals" / "environment" / "simulation"
FAKE = SIMULATION / "fake_adb.py"
MIB = 1 << 20
SERIAL = "SECRETSERIAL0001"
OPERATOR = "ExampleTel"
PERSONAL_APP = "com.example.personal.diary"
Setting = Union[str, int, bool, list[str], list[list[str]], dict[str, str]]

# name, start, size, the partition number it has as a device file (0: none, an address on mmcblk0)
OLD_AREAS = (
    ("mbr", 0x0, 0x80000, 0),
    ("ebr1", 0x80000, 0x80000, 1),
    ("pro_info", 0x100000, 0x80000, 0),
    ("nvram", 0x180000, 0x100000, 0),
    ("bootimg", 0x280000, 0x300000, 0),
    ("recovery", 0x580000, 0x200000, 0),
    ("logo", 0x780000, 0x80000, 0),
    ("android", 0x800000, 0x600000, 3),
    ("cache", 0xE00000, 0x200000, 4),
    ("usrdata", 0x1000000, 0x400000, 5),
    ("fat", 0x1400000, 0x400000, 6),
)
NEW_AREAS = (
    ("boot", 1 * MIB, 3 * MIB, 1),
    ("recovery", 4 * MIB, 2 * MIB, 2),
    ("modemst1", 6 * MIB, 1 * MIB, 3),
    ("system", 7 * MIB, 6 * MIB, 4),
    ("cache", 13 * MIB, 2 * MIB, 5),
    ("userdata", 15 * MIB, 4 * MIB, 6),
    ("persist", 19 * MIB, 1 * MIB, 7),
    ("misc", 20 * MIB, MIB // 2, 8),
)
DISK = 24 * MIB

OLD_PROPS = {
    "ro.product.brand": "ExampleBrand",
    "ro.product.manufacturer": "ExampleBrand",
    "ro.product.model": "Tab 7 HD",
    "ro.product.device": "tab7hd",
    "ro.product.board": "tab7hd",
    "ro.product.name": "tab7hd",
    "ro.build.fingerprint": "ExampleBrand/tab7hd/tab7hd:4.2.2/JDQ39/1400000000:user/test-keys",
    "ro.build.version.release": "4.2.2",
    "ro.build.version.sdk": "17",
    "ro.build.type": "user",
    "ro.build.tags": "test-keys",
    "ro.build.display.id": "TAB7HD_V05",
    "ro.hardware": "mt8312",
    "ro.mediatek.platform": "MT8312",
    "ro.product.cpu.abi": "armeabi-v7a",
    "ro.product.cpu.abi2": "armeabi",
    "ro.serialno": SERIAL,
    "ro.boot.serialno": SERIAL,
    "gsm.operator.alpha": OPERATOR,
    "ro.debuggable": "0",
}
NEW_PROPS = {
    "ro.product.brand": "examplephone",
    "ro.product.manufacturer": "ExampleCorp",
    "ro.product.model": "EX-100",
    "ro.product.device": "ex100",
    "ro.product.board": "msm8953",
    "ro.board.platform": "msm8953",
    "ro.hardware": "qcom",
    "ro.build.fingerprint": "examplephone/ex100/ex100:9/PKQ1/1500000000:user/release-keys",
    "ro.build.version.release": "9",
    "ro.build.version.sdk": "28",
    "ro.build.version.security_patch": "2020-03-01",
    "ro.build.type": "user",
    "ro.build.tags": "release-keys",
    "ro.product.cpu.abilist": "arm64-v8a,armeabi-v7a,armeabi",
    "ro.treble.enabled": "true",
    "ro.boot.verifiedbootstate": "green",
    "ro.boot.flash.locked": "1",
    "ro.oem_unlock_supported": "1",
    "ro.crypto.state": "encrypted",
    "ro.serialno": SERIAL,
    "gsm.operator.alpha": OPERATOR,
}
OLD_TEXTS = {
    "cat /proc/cpuinfo": "Processor\t: ARMv7 Processor rev 3 (v7l)\nprocessor\t: 0\nBogoMIPS\t: 2589.72\n\nprocessor\t: 1\nBogoMIPS\t: 2589.72\n\nFeatures\t: swp half thumb fastmult vfp edsp neon vfpv3 tls vfpv4 idiva idivt\nCPU architecture: 7\n\nHardware\t: MT8312\nRevision\t: 0000\nSerial\t\t: 0000000000000000\n",
    "cat /proc/version": "Linux version 3.4.67 (builder@buildhost) (gcc version 4.7 (GCC) ) #1 SMP PREEMPT Mon May 12 10:11:12 CST 2014\n",
    "cat /proc/meminfo": "MemTotal:         985012 kB\nMemFree:          100000 kB\nSwapTotal:             0 kB\n",
    "dumpsys battery": "Current Battery Service state:\n  AC powered: false\n  USB powered: true\n  status: 2\n  health: 2\n  present: true\n  level: 64\n  scale: 100\n  voltage:3900\n  temperature: 290\n  technology: Li-ion\n",
    "dumpsys window": "WINDOW MANAGER DISPLAY CONTENTS (dumpsys window displays)\n  Display: mDisplayId=0\n    init=1024x600 160dpi cur=1024x600 app=1024x552 rng=600x552-1024x976\n",
    "pm list features": "feature:android.hardware.camera\nfeature:android.hardware.camera.front\nfeature:android.hardware.telephony\nfeature:android.hardware.wifi\nfeature:android.hardware.bluetooth\n",
    "pm list packages -s -f": "package:/system/app/Settings.apk=com.android.settings\npackage:/system/app/Launcher2.apk=com.android.launcher\n",
    "pm list packages -3": f"package:{PERSONAL_APP}\n",
    "dumpsys sensorservice": "Sensor List:\nMMA8452Q 3-axis Accelerometer                    | Freescale       | version=1 |<0x00000001>| type=1 | maxRate= 200.00Hz\nActive sensors:\n",
    'for d in /sys/bus/i2c/devices/*; do echo "$d $(cat $d/name 2>/dev/null)"; done': "/sys/bus/i2c/devices/0-004c mma8452\n/sys/bus/i2c/devices/1-005d gslX680\n/sys/bus/i2c/devices/i2c-0 mt-i2c\n",
    "cat /proc/bus/input/devices": 'I: Bus=0019 Vendor=0000 Product=0000 Version=0000\nN: Name="mtk-tpd"\nP: Phys=\n\nI: Bus=0019\nN: Name="mtk-kpd"\n',
    "cat /proc/modules": "mtk_stp_wmt 100000 3 - Live 0x00000000\nmtk_wmt_wifi 20000 0 - Live 0x00000000\n",
    "ls /system/lib/hw /vendor/lib/hw /system/lib64/hw /vendor/lib64/hw 2>/dev/null": "/system/lib/hw:\nsensors.default.so\nlights.default.so\n",
}
NEW_TEXTS = {
    "cat /proc/cpuinfo": "processor\t: 0\nBogoMIPS\t: 38.40\n\nprocessor\t: 1\nBogoMIPS\t: 38.40\n\nHardware\t: Qualcomm Technologies, Inc MSM8953\n",
    "cat /proc/version": "Linux version 3.18.71-perf (builder@buildhost) (gcc version 4.9.x (GCC) ) #1 SMP PREEMPT Thu Jan 2 03:04:05 UTC 2020\n",
    "cat /proc/meminfo": "MemTotal:        2915340 kB\nSwapTotal:       1048572 kB\n",
    "dumpsys battery": "Current Battery Service state:\n  AC powered: false\n  USB powered: true\n  status: 5\n  health: 2\n  level: 100\n  scale: 100\n  voltage: 4350\n  temperature: 250\n  technology: Li-poly\n",
    "wm size": "Physical size: 1080x1920\n",
    "wm density": "Physical density: 480\n",
    "getenforce": "Enforcing\n",
    "pm list features": "feature:android.hardware.camera\nfeature:android.hardware.telephony\nfeature:android.hardware.wifi\nfeature:android.hardware.nfc\n",
    "pm list packages -s -f": "package:/system/app/Settings/Settings.apk=com.android.settings\n",
    "pm list packages -3": f"package:{PERSONAL_APP}\n",
    "dumpsys sensorservice": "Sensor List:\n0x00000001) BMI160 Accelerometer        | BOSCH           | ver: 1 | type: android.sensor.accelerometer(1) | perm: n/a\nFusion States:\n",
}


def disk_bytes() -> bytes:
    """24 MB of fixed made-up content. It contains line ends, so a transfer that rewrites them shows."""
    return hashlib.shake_256(b"revive-old-android test disk").digest(DISK)


BY_NAME = "ls -l /dev/block/platform/*/by-name /dev/block/platform/*/*/by-name /dev/block/by-name /dev/block/bootdevice/by-name 2>/dev/null"


def partitions_text(nodes: dict[str, dict[str, str | int]]) -> str:
    rows = "".join(f" 179 {index:>8} {int(entry['size']) // 1024:>10} {name.rsplit('/', 1)[1]}\n" for index, (name, entry) in enumerate(sorted(nodes.items())))
    return "major minor  #blocks  name\n\n" + rows


def make_device(home: Path, kind: str = "new", more_answers: dict[str, str] | None = None, **changes: Setting) -> dict[str, str]:
    """Build the folder fake_adb.py answers from, and return the environment that points to it."""
    old = kind == "old"
    home.mkdir(parents=True, exist_ok=True)
    (home / "disk.img").write_bytes(disk_bytes())
    for name in ("boot0", "boot1", "card"):
        (home / f"{name}.img").write_bytes(hashlib.shake_256(name.encode()).digest(MIB))
    nodes: dict[str, dict[str, str | int]] = {"/dev/block/mmcblk0": {"file": "disk.img", "offset": 0, "size": DISK}}
    for _name, start, size, number in OLD_AREAS if old else NEW_AREAS:
        if number:
            nodes[f"/dev/block/mmcblk0p{number}"] = {"file": "disk.img", "offset": start, "size": size}
    nodes["/dev/block/mmcblk0boot0"] = {"file": "boot0.img", "offset": 0, "size": MIB}
    nodes["/dev/block/mmcblk0boot1"] = {"file": "boot1.img", "offset": 0, "size": MIB}
    nodes["/dev/block/mmcblk1"] = {"file": "card.img", "offset": 0, "size": MIB}
    texts = dict(OLD_TEXTS if old else NEW_TEXTS)
    texts["getprop"] = "".join(f"[{key}]: [{value}]\n" for key, value in (OLD_PROPS if old else NEW_PROPS).items())
    texts["cat /proc/partitions"] = partitions_text(nodes)
    if old:
        rows = [f"{name:<12} 0x{size:016x}   0x{start:016x}   2   /dev/block/mmcblk0{f'p{number}' if number else ''}\n" for name, start, size, number in OLD_AREAS]
        rows.insert(0, f"{'preloader':<12} 0x{MIB:016x}   0x{0:016x}   2   /dev/misc-sd\n")
        rows.append(f"{'bmtpool':<12} 0x{0x1500000:016x}   0x{0xFFFF00A8:016x}   2   /dev/block/mmcblk0\n")
        texts["cat /proc/dumchar_info"] = "Part_Name\tSize\tStartAddr\tType\tMapTo\n" + "".join(rows) + "Part_Name:Partition name you should open;\nSize:size of partition\n"
    else:
        links = "".join(f"lrwxrwxrwx 1 root root 21 1970-01-01 00:00 {name} -> /dev/block/mmcblk0p{number}\n" for name, _start, _size, number in NEW_AREAS)
        texts[BY_NAME] = "/dev/block/platform/soc/7824900.sdhci/by-name:\ntotal 0\n" + links
    texts.update(more_answers or {})
    answers: dict[str, str] = {}
    for index, (command, content) in enumerate(texts.items()):
        name = "getprop.txt" if command == "getprop" else f"answer-{index}.txt"
        (home / name).write_text(content)
        answers[command] = name
    spec: dict[str, object] = {
        "serial": SERIAL,
        "state": "device",
        "uid": 2000,
        "adb_root": False,
        "su": "",
        "exec_out": not old,
        "old_shell": old,
        "hashers": ["md5"] if old else ["sha256sum", "md5sum"],
        "answers": answers,
        "nodes": nodes,
    }
    spec.update(changes)
    (home / "device.json").write_text(json.dumps(spec, indent=1))
    return {**os.environ, "FAKE_ADB_DEVICE": str(home)}


def run_script(name: str, *args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, "-B", str(SCRIPTS / name), *args], check=False, capture_output=True, text=True, env=env, timeout=120)


def region(start: int, size: int) -> bytes:
    return disk_bytes()[start : start + size]
