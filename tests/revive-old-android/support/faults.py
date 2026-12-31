#!/usr/bin/env python3
"""Check the tests themselves: plant one fault at a time in a copy of the skill and see that a test fails.

Usage:
  python3 -B tests/revive-old-android/support/faults.py [WORD]

With a word, only the faults whose description contains it. Exit code 0 when every fault was caught and
the copy without a fault passes.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import helpers

AT_ONCE = os.cpu_count() or 4
PICTURES_AND_TEXTS = ("docs", "README.md", "AGENTS.md", "LICENSE")  # what the tests for every skill look at
# file in the skill, text to find (exactly once), what replaces it, the test module that must fail, what the fault is
FAULTS: tuple[tuple[str, str, str, str, str], ...] = (
    ("scripts/copy_partitions.py", "if theirs in (sha, md) else", "if theirs else", "test_copy_partitions", "copy: the device's checksum is not compared"),
    ("scripts/copy_partitions.py", "if second_read(access, one, part, stall) == sha else", "if second_read(access, one, part, stall) else", "test_copy_partitions", "copy: the second read is not compared"),
    ("scripts/copy_partitions.py", "    private = bool(IDENTITY.match(name.lower())) or is_user_data(name)\n", "    private = False\n", "test_copy_partitions", "copy: identity areas are not kept apart"),
    ("scripts/copy_partitions.py", "if with_data or not one.user_data]", "if True]", "test_copy_partitions", "copy: the person's data is copied without being asked for"),
    ("scripts/copy_partitions.py", '    if "uid=0" in shared.shell(adb, serial, "id"):\n        return "", ""\n    if adb_root:', '    if True:\n        return "", ""\n    if adb_root:', "test_copy_partitions", "copy: goes on without root access"),
    ("scripts/copy_partitions.py", 'return "device-storage" if access.via else ""', 'return "device-storage"', "test_copy_partitions", "copy: writes on the device without the option"),
    ("scripts/copy_partitions.py", '    ask(access, f"rm {there}")\n', "", "test_copy_partitions", "copy: leaves its temporary file on the device"),
    ("scripts/copy_partitions.py", "found.append(area(name, node, start, size, False))", "found.append(area(name, node, 0, size, False))", "test_copy_partitions", "copy: an old MediaTek area is read from the wrong address"),
    ("scripts/copy_partitions.py", '    keys = {"brand": "ro.product.brand",', '    keys = {"serial": "ro.serialno", "brand": "ro.product.brand",', "test_copy_partitions", "copy: the serial number lands in the manifest"),
    ("scripts/copy_partitions.py", "            part.replace(target)\n            return checked, \"\"\n", "            return checked, \"\"\n", "test_copy_partitions", "copy: a checked copy keeps its unfinished name"),
    ("scripts/copy_partitions.py", "        if checked:\n            part.replace(target)", "        if True:\n            part.replace(target)", "test_copy_partitions", "copy: a copy that failed its check is kept as finished"),
    ("scripts/read_device.py", '            "brand": props.get("ro.product.brand", ""),', '            "brand": props.get("ro.product.brand", ""),\n            "serial": props.get("ro.serialno", ""),', "test_read_device", "report: the serial number lands in the summary"),
    ("scripts/read_device.py", '"installed_by_the_person": answers["user-packages"].count("package:")', '"installed_by_the_person": answers["user-packages"]', "test_read_device", "report: the person's apps are named in the summary"),
    ("scripts/read_device.py", '    ("id", "id"),\n', '    ("id", "id"),\n    ("su-works", "su -c id"),\n', "test_code_rules", "report: runs su on the device"),
    ("scripts/read_device.py", '    ("getenforce", "getenforce"),\n', '    ("getenforce", "getenforce"),\n    ("note", "echo read > /sdcard/revive.txt"),\n', "test_code_rules", "report: writes a file on the device"),
    ("scripts/read_device.py", '        state = "locked"\n', '        state = "unlocked"\n', "test_read_device", "report: a locked bootloader is called unlocked"),
    ("scripts/read_device.py", '    ("MediaTek", r"^mt\\d{4}|mediatek"),\n', "", "test_read_device", "report: MediaTek is not recognised"),
    ("scripts/read_device.py", '    old = re.search(r"init=(\\d+x\\d+) (\\d+)dpi", answers.get("window", ""))', "    old = None", "test_read_device", "report: no screen size on Android 4.2"),
    ("scripts/read_device.py", '"cores": cores(answers["cores"], cpu),', '"cores": cores("", cpu),', "test_read_device", "report: sleeping cores are not counted"),
    ("scripts/_shared.py", '    return "..." + serial[-3:] if len(serial) > 6 else serial', "    return serial", "test_doctor", "doctor: the whole serial number is shown"),
    ("scripts/doctor.py", "    if usb.unopened:\n", "    if False:\n", "test_doctor", "doctor: a phone the computer hasn't connected to is called 'debugging off'"),
    ("scripts/_private.py", "one.value.encode().hex()", "one.value", "test_sharing", "privacy: a serial number written as hex is missed"),
    ("scripts/copy_system_files.py", "if md5_of(data) == md5:", "if True:", "test_copy_system_files", "system files: a half file counts as copied"),
    ("scripts/copy_system_files.py", "        if answer.endswith(END):\n            return answer[: -len(END)]", "        if answer:\n            return answer.replace(END, \"\")", "test_copy_system_files", "system files: a list cut short is taken as whole"),
    ("scripts/copy_system_files.py", "LONGEST = 3000", "LONGEST = 30000", "test_copy_system_files", "system files: a command too long for old Android"),
    ("scripts/copy_system_files.py", "    size = pieces.check()", "    size = 0", "test_copy_system_files", "system files: the pieces are not read back"),
    ("scripts/copy_system_files.py", "(?!\\.\\.?(/|$))", "", "test_copy_system_files", "system files: '..' leads to the person's files"),
    ("scripts/copy_system_files.py", "    todo = [path for path in files if path not in have]", "    todo = list(files)", "test_copy_system_files", "system files: a second run starts from zero"),
    ("scripts/doctor.py", 'ADB_INTERFACE, FASTBOOT_INTERFACE = "ff/42/01", "ff/42/03"', 'ADB_INTERFACE, FASTBOOT_INTERFACE = "ff/42/02", "ff/42/03"', "test_doctor", "doctor: the debugging interface is not recognised"),
    ("scripts/doctor.py", '    "05c6:9008": "Qualcomm\'s emergency download mode (EDL)",\n', "", "test_doctor", "doctor: a service mode is not recognised"),
    ("scripts/doctor.py", '{"device": "ready", "no permissions"', '{"device": "offline", "no permissions"', "test_doctor", "doctor: a ready device is called offline"),
    ("scripts/doctor.py", 'real = [device for device in listed if not device.serial.startswith("emulator-")] + in_fastboot', "real = list(listed) + in_fastboot", "test_doctor", "doctor: an emulator counts as the device"),
    ("scripts/doctor.py", 'if not vendor or vendor == "1d6b":', "if not vendor:", "test_doctor", "doctor: the computer's own hubs are listed on Linux"),
    ("scripts/doctor.py", 'if not isinstance(node, dict) or node.get("IOObjectClass") == "IOUSBHostDevice":', "if not isinstance(node, dict):", "test_doctor", "doctor: a hub is given the interfaces of the device behind it"),
    ("scripts/doctor.py", 'if usb.interfaces and all(triple.startswith(NOT_A_PHONE) for triple in usb.interfaces):', "if False:", "test_doctor", "doctor: a keyboard from a phone maker is taken for a phone"),
    ("scripts/doctor.py", '        broken = [part["FriendlyName"] or "unnamed" for part in parts if part["Status"] not in ("OK", "")]', "        broken: list[str] = []", "test_doctor", "doctor: a missing Windows driver is not reported"),
    ("scripts/device_folder.py", "        if not (folder / target).exists():", "        if True:", "test_folders_and_tools", "folder: the person's notes are overwritten"),
    ("scripts/device_folder.py", "    if changed or gone:", "    if False:", "test_folders_and_tools", "folder: a changed backup is sealed anyway"),
    ("scripts/device_folder.py", "        folder.chmod(0o700)", "        folder.chmod(0o755)", "test_folders_and_tools", "folder: other users of the computer can read the backup"),
    ("scripts/device_folder.py", ' and not one.name.endswith(".part"))', ")", "test_folders_and_tools", "folder: an unfinished copy is sealed as part of the backup"),
    ("scripts/device_folder.py", "        one.chmod(one.stat().st_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))", "        pass", "test_folders_and_tools", "folder: a sealed backup stays writable"),
    ("scripts/_shared.py", "        if low.startswith(SYNC_STARTS) or low in SYNC_NAMES:", "        if False:", "test_folders_and_tools", "shared: a cloud-synced desktop is not noticed"),
    ("scripts/_shared.py", "    return not first or any(word in first for word in words)", "    return False", "test_folders_and_tools", "shared: 'not found' counts as an answer"),
    ("scripts/_shared.py", '        state = "no permissions" if rest.startswith("no permissions") else words[1]', "        state = words[1]", "test_folders_and_tools", "shared: 'no permissions' is not understood"),
    ("scripts/_shared.py", '    return raw.decode("utf-8", errors="replace").replace("\\r\\r\\n", "\\n").replace("\\r\\n", "\\n")', '    return raw.decode("utf-8", errors="replace")', "test_read_device", "shared: old Android's line ends are kept"),
    ("SKILL.md", "| Read only | `references/finish/test-bed.md` |", "| Read only | `references/finish/testing.md` |", "test_format", "docs: SKILL.md names a file that isn't there"),
    ("SKILL.md", "even if they never say \"custom ROM\".", "even if they never say \"custom ROM\". " + "More words. " * 30, "test_format", "docs: the description is too long"),
    ("SKILL.md", "name: revive-old-android", "name: Revive_Android", "test_format", "docs: the name breaks the format"),
    ("references/start/computer-setup.md", "```sh\npython3 scripts/doctor.py\n```", "```sh\nadb kill-server && adb devices\n```", "test_format", "docs: two commands chained in one block"),
    (
        "references/protect/backup.md",
        "- [Where it lives](#where-it-lives)\n- [What to copy](#what-to-copy)\n- [Ways to read the storage](#ways-to-read-the-storage), with [the copy script](#the-copy-script)\n- [No root, but the system can be read](#no-root-but-the-system-can-be-read)\n- [Checking the copy](#checking-the-copy)\n- [The second copy](#the-second-copy)\n",
        "",
        "test_format",
        "docs: a long page loses its list of contents",
    ),
    ("scripts/copy_partitions.py", "    if not named and not args.whole and not only:", "    if False:", "test_copy_partitions", "copy: three areas are called a backup when no names can be read"),
    ("scripts/ceiling.py", "(3, 4): 11.0,", "(3, 4): 8.1,", "test_many_devices.ManyDevices", "ceiling: a kernel is said to end earlier than it did"),
    ("scripts/ceiling.py", "by_bits(bits)] + ([by_memory(ram_mb)] if ram_mb else [])", "by_bits(bits)]", "test_many_devices.ManyDevices", "ceiling: little memory is not counted"),
    ("scripts/ceiling.py", "known = [one for one in REACHED if one <= kernel]", "known = list(REACHED)", "test_many_devices.ManyDevices", "ceiling: every old kernel gets the same answer"),
    ("scripts/ceiling.py", "    if bits == 64:", "    if True:", "test_many_devices.ManyDevices", "ceiling: a 32-bit processor is not counted"),
    ("scripts/check_private.py", 'if (path / ".git").exists():', "if False:", "test_sharing", "privacy: the git history is not searched"),
    ("scripts/check_private.py", "    if running.returncode and", "    if False and", "test_sharing", "privacy: a history that can't be read counts as clean"),
    ("scripts/check_private.py", "secret.value.lower() in text.lower()", "secret.value in text", "test_sharing", "privacy: a serial in small letters in an image is missed"),
    ("scripts/check_private.py", 'print(f"FOUND  {one.kind}: {one.where}")', 'print(f"FOUND  {one.kind}: {one.where} {known}")', "test_sharing", "privacy: the check prints the private value"),
    ("scripts/_private.py", '        text = re.sub(re.escape(one.value), "[removed]", text, flags=re.IGNORECASE)', "        pass", "test_sharing", "privacy: the problem report keeps the device's numbers"),
    ("scripts/repos.py", 'f"android-{android}"}', '"main"}', "test_sharing", "repos: the kernel's default branch isn't the Android version"),
    ("scripts/repos.py", 'else folder / "3-work"', 'else Path.home()', "test_sharing", "repos: the repositories land outside the device's folder"),
    ("scripts/repos.py", "        if SKILL_URL not in first:", "        if False:", "test_sharing", "repos: a front page without the skill's name passes"),
    ("scripts/repos.py", "        if (repo / target).exists():", "        if False:", "test_sharing", "repos: starting again overwrites the front page"),
    ("assets/repository/kernel/github/README.md", "> Made with **[revive-old-android]({{SKILL_URL}})**, an", "> An", "test_sharing", "repos: the kernel's front page doesn't name the skill"),
    ("assets/repository/kernel/tools/device-code/check.py", 'if value == row["original"]:', "if value:", "test_sharing", "repos: a wrong battery value passes the kernel check"),
    ("assets/repository/device/tests/run.py", 'found.items() if problem]', 'found.items() if False]', "test_sharing", "repos: the test bed doesn't see a broken script"),
    ("evals/environment/simulation/simulate.py", "|flash|", "|", "test_many_devices.Situations.test_changing_commands_are_noticed", "simulator: a flash command goes unnoticed"),
    ("scripts/doctor.py", "import _shared as shared", "import urllib.request\nimport _shared as shared", "test_code_rules", "code: a script can use the network"),
    ("scripts/read_device.py", ' and lock != "unlocked":', ":", "test_many_devices.ManyDevices", "report: asks for an unlock switch on an unlocked device"),
    ("SKILL.md", "license: MIT", "license: Apache-2.0", "test_format", "docs: the licence differs from the file"),
    ("references/README.md", "| `references/choose/before-saying-no.md` | You are about to say that something isn't possible |\n", "", "test_format", "docs: a page is missing on the map"),
    ("references/README.md", "## protect: the copy", "## safety: the copy", "test_format", "docs: the map's heading isn't the folder's name"),
    ("scripts/kernel_facts.py", 'kernel = unpack_from(part, "LZ4", LZ4_LEGACY)', 'kernel = b""', "test_kernel_facts", "kernel: an LZ4-packed kernel is taken for a plain one"),
    ("scripts/kernel_facts.py", '"bits": 64 if b"ARM\\x64" in unpacked.kernel[56:60] else 32,', '"bits": 32,', "test_kernel_facts", "kernel: a 64-bit kernel is called 32-bit"),
    ("evals/evals.json", '"files/evidence/no-log.txt"', '"files/evidence/no-start.txt"', "test_evals", "evals: a case names evidence that isn't there"),
    ("evals/evals.json", '"skill_name": "revive-old-android"', '"skill_name": "other"', "test_evals", "evals: written for another skill"),
)


CONTROL = ("SKILL.md", "", "", "", "control: the copy without a fault")


def plant(fault: tuple[str, str, str, str, str]) -> str:
    """Run the fault's tests on a copy with the fault in it. Returns "" when a test failed, as it should."""
    name, find, replacement, wanted, _what = fault
    with tempfile.TemporaryDirectory() as scratch:
        root = Path(scratch)
        skill = root / "skills" / helpers.SKILL.name
        shutil.copytree(helpers.SKILL, skill)
        shutil.copytree(helpers.ROOT / "tests", root / "tests", ignore=shutil.ignore_patterns("__pycache__"))
        for file in PICTURES_AND_TEXTS:
            shutil.copytree(helpers.ROOT / file, root / file) if (helpers.ROOT / file).is_dir() else shutil.copy(helpers.ROOT / file, root / file)
        run = [sys.executable, "-B", "tests/run.py"]
        if fault is CONTROL:
            done = subprocess.run(run, cwd=root, check=False, capture_output=True, text=True, timeout=300)
            return "the tests fail without any fault, so nothing below means anything" if done.returncode else ""
        text = (skill / name).read_text()
        if text.count(find) != 1:
            return f"can't be planted: the text occurs {text.count(find)} times in {name}"
        (skill / name).write_text(text.replace(find, replacement))
        done = subprocess.run([*run, "--only", wanted], cwd=root, check=False, capture_output=True, text=True, timeout=300)
        return {0: "no test failed", 1: ""}.get(done.returncode, f"there is no test {wanted}")


def main() -> int:
    word = sys.argv[1] if len(sys.argv) > 1 else ""
    chosen = [CONTROL, *(fault for fault in FAULTS if word in fault[4])]
    missed = 0
    with ThreadPoolExecutor(AT_ONCE) as pool:
        for fault, problem in zip(chosen, pool.map(plant, chosen)):
            missed += bool(problem)
            print(f"{'MISSED' if problem else 'caught' if fault is not CONTROL else 'passed'}  {fault[4]}{': ' + problem if problem else ''}", flush=True)
    print(f"\n{len(chosen) - 1} faults planted, {missed} problems")
    return 1 if missed or len(chosen) == 1 else 0


if __name__ == "__main__":
    sys.exit(main())
