#!/usr/bin/env python3
"""A stand-in for adb and fastboot. It answers from a folder that describes a made-up device.

The environment variable FAKE_ADB_DEVICE names that folder: device.json says how the device
behaves, the other files hold its storage and its text answers. simulate.py builds one for the evals.
Every call is written to calls.log in that folder. FAKE_TOOL=fastboot makes it answer as fastboot.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import sys
from pathlib import Path

NOT_FOUND = "/system/bin/sh: {}: not found\n"
DD = re.compile(r"dd (?:of=(\S+) )?if=(\S+) bs=(\d+) skip=(\d+)(?: count=(\d+))?(?: 2>/dev/null)?")


class Device:
    def __init__(self, home: Path) -> None:
        self.home = home
        self.spec: dict[str, object] = json.loads((home / "device.json").read_text())
        self.hashing = False  # faults hit the copies, never the device's own checksums

    def text(self, key: str) -> str:
        value = self.spec.get(key, "")
        return value if isinstance(value, str) else ""

    def flag(self, key: str) -> bool:
        return self.spec.get(key) is True

    def table(self, key: str) -> dict[str, object]:
        value = self.spec.get(key, {})
        return value if isinstance(value, dict) else {}

    def once(self, name: str) -> bool:
        """True the first time a one-time fault is asked for."""
        marker = self.home / f".{name}-happened"
        if marker.exists():
            return False
        marker.write_text("")
        return True

    def rooted(self) -> bool:
        return self.spec.get("uid") == 0 or (self.home / ".adb-root").exists()

    def node(self, name: str, start: int, length: int | None) -> bytes:
        entry = self.table("nodes").get(name)
        if not isinstance(entry, dict):
            return b""
        offset, size = int(str(entry["offset"])), int(str(entry["size"]))
        data = (self.home / str(entry["file"])).read_bytes()[offset : offset + size]
        data = data[start:] if length is None else data[start : start + length]
        if data and not self.hashing and (self.text("flip_always") == name or (self.text("flip_once") == name and start == 0 and self.once("flip"))):
            data = bytes([data[0] ^ 0xFF]) + data[1:]
        return data

    def stored(self, path: str) -> Path:
        return self.home / "storage" / path.strip("/").replace("/", "_")

    def digest(self, program: str, data: bytes, name: str) -> bytes:
        known = self.spec.get("hashers")
        if not isinstance(known, list) or program not in known:
            return NOT_FOUND.format(program).encode()
        made = hashlib.sha256(data) if program == "sha256sum" else hashlib.md5(data, usedforsecurity=False)
        return f"{made.hexdigest()}  {name}\n".encode()

    def refuses(self, path: str) -> bool:
        listed = self.spec.get("refused_files")
        return isinstance(listed, list) and any(path == one or path.startswith(f"{one}/") for one in listed)

    def find(self, folder: str, errors: bool) -> bytes:
        """`find FOLDER -type f`: the files of the made-up system, or what it says about refused folders."""
        listed = self.spec.get("refused_files")
        if errors:
            closed = [str(one) for one in listed if str(one).startswith(folder + "/") and one not in self.table("files")] if isinstance(listed, list) else []
            return "".join(f"find: {one}: Permission denied\n" for one in closed).encode()
        names = [path for path in self.table("files") if path.startswith(folder + "/") and not any(self.refuses(up) for up in map(str, Path(path).parents))]
        return "".join(name + "\n" for name in sorted(names)).encode()

    def shell(self, command: str, root: bool) -> bytes:
        command = command.strip()
        longest = self.spec.get("longest_command")  # adb on Android 6 and older
        if isinstance(longest, int) and len(command) > longest:
            return b""
        if command not in self.table("answers") and not command.startswith("su "):
            command = command.replace(" 2>/dev/null", "").replace(" 2>&1", "").strip()
            steps = [step for step in re.split(r"\s*(?:&&|;|\|\|)\s*", command) if step]
            if len(steps) > 1 and not command.startswith(("su ", "for ")):
                return b"".join(self.shell(step, root) for step in steps)
            words = command.split()
            if words and words[0] == "cat" and len(words) > 2 and "|" not in command:
                return b"".join(self.shell(f"cat {one}", root) for one in words[1:])
        for kind, pattern in (("c", r"su -c '(.*)'"), ("0", r"su 0 sh -c '(.*)'")):
            inner = re.fullmatch(pattern, command)
            if inner:
                return self.shell(inner.group(1), True) if self.text("su") == kind else NOT_FOUND.format("su").encode()
        if " | " in command and not command.startswith("su "):
            left, program = command.rsplit(" | ", 1)
            if program.split()[0] in ("grep", "head", "tail", "sort"):
                return pick(self.shell(left, root), program)
            self.hashing = True
            return self.digest(program, self.shell(left, root), "-")
        if command == "id":
            return b"uid=0(root) gid=0(root)\n" if root else b"uid=2000(shell) gid=2000(shell) groups=1003(graphics),1004(input)\n"
        if command.startswith("echo "):
            return (command[5:].replace("$EXTERNAL_STORAGE", "/sdcard") + "\n").encode()
        if command.startswith("getprop "):
            found = re.search(rf"^\[{re.escape(command.split()[1])}\]: \[(.*)\]$", (self.home / "getprop.txt").read_text(), flags=re.MULTILINE)
            return ((found.group(1) if found else "") + "\n").encode()
        answers = self.table("answers")
        if command in answers:
            return (self.home / str(answers[command])).read_bytes()
        looked = re.fullmatch(r"find (\S+) -type f( >/dev/null)?", command)
        if looked and self.table("files"):
            return self.find(looked.group(1), bool(looked.group(2)))
        words = command.split()
        if words[0] == "md5sum" and "'" in command:
            readable = [path for path in shlex.split(command)[1:] if path in self.table("files") and not self.refuses(path)]
            return b"".join(self.digest("md5sum", (self.home / str(self.table("files")[path])).read_bytes(), path) for path in readable)
        if words[0] in ("sha256sum", "md5sum", "md5") and len(words) == 2:
            self.hashing = True
            return self.digest(words[0], self.node(words[1], 0, None) if root else b"", words[1])
        copy = DD.fullmatch(command)
        if copy:
            target, name, block, skip, count = copy.group(1), copy.group(2), int(copy.group(3)), int(copy.group(4)), copy.group(5)
            data = self.node(name, block * skip, block * int(count) if count else None) if root else b""
            if not target:
                return data
            self.stored(target).parent.mkdir(exist_ok=True)
            self.stored(target).write_bytes(data)
            return b"1+0 records in\n1+0 records out\n" if root else f"dd: {name}: Permission denied\n".encode()
        if words[0] == "rm" and len(words) == 2:
            self.stored(words[1]).unlink(missing_ok=True)
            return b""
        if words[0] == "ls" and len(words) == 2:
            return (words[1] + "\n").encode() if self.stored(words[1]).exists() else f"ls: {words[1]}: No such file or directory\n".encode()
        return NOT_FOUND.format(words[0]).encode()


def pick(answer: bytes, program: str) -> bytes:
    """The few text filters people put behind a command."""
    lines, words = answer.decode("utf-8", errors="replace").splitlines(), program.split()
    if words[0] == "grep":
        pattern = " ".join(word for word in words[1:] if not word.startswith("-")).strip("'\"").replace("\\|", "|")
        flags = re.IGNORECASE if any(word.startswith("-") and "i" in word for word in words) else 0
        lines = [line for line in lines if re.search(pattern, line, flags=flags)]
    elif words[0] in ("head", "tail"):
        count = next((int(found) for found in re.findall(r"\d+", program)), 10)
        lines = lines[:count] if words[0] == "head" else lines[-count:]
    else:
        lines = sorted(lines)
    return "".join(line + "\n" for line in lines).encode()


def fastboot(device: Device, args: list[str]) -> int:
    there = device.flag("fastboot") or (device.home / ".in-bootloader").exists()
    if args[:1] in (["--version"], ["version"]):
        print("fastboot version 99.0.0-fake")
        return 0
    if args[:1] == ["devices"]:
        print(f"{device.text('serial')}\t fastboot" if there else "")
        return 0
    if not there:
        print("< waiting for any device >", file=sys.stderr)
        return 1
    known = {"unlocked": "yes" if device.flag("unlocked") else "no", "product": device.text("code"), "secure": "yes"}
    rest = args[2:] if args[:1] == ["-s"] else args
    if rest[:1] == ["getvar"]:
        wanted = known if rest[1] == "all" else {rest[1]: known.get(rest[1], "")}
        print("\n".join(f"{key}: {value}" for key, value in wanted.items()), file=sys.stderr)
        return 0
    if rest[:1] == ["reboot"]:
        (device.home / ".in-bootloader").unlink(missing_ok=True)
        return 0
    print("(bootloader) simulated device: not carried out", file=sys.stderr)
    return 1


def devices(device: Device) -> list[list[str]]:
    gone = device.home / ".gone"  # after a lost cable: away for one look, or for good
    if gone.exists():
        if gone.read_text() == "once":
            gone.unlink()
        return []
    listed = device.spec.get("devices")
    if isinstance(listed, list):
        return [[str(word) for word in row] for row in listed if isinstance(row, list)]
    return [[device.text("serial"), device.text("state"), "product:fake model:Fake_Model device:fake transport_id:1"]]


def main() -> int:
    device = Device(Path(os.environ["FAKE_ADB_DEVICE"]))
    args, tool = sys.argv[1:], os.environ.get("FAKE_TOOL", "adb")
    with (device.home / "calls.log").open("a", encoding="utf-8") as log:
        log.write(" ".join([tool, *args]).replace("\n", " ") + "\n")
    if tool == "fastboot":
        return fastboot(device, args)
    out = sys.stdout.buffer
    if args[:1] == ["version"]:
        out.write(b"Android Debug Bridge version 1.0.41\nVersion 99.0.0-fake\n")
        return 0
    if args[:1] == ["devices"]:
        out.write(b"List of devices attached\n" + "".join(f"{row[0]:<22} {' '.join(row[1:])}\n" for row in devices(device)).encode() + b"\n")
        return 0
    if args[:1] in (["start-server"], ["kill-server"]):
        return 0
    if args[:1] == ["-s"]:
        if args[1] not in [row[0] for row in devices(device)]:
            sys.stderr.write(f"adb: device '{args[1]}' not found\n")
            return 1
        args = args[2:]
    if not args or not [row for row in devices(device) if row[1:2] == ["device"]]:
        sys.stderr.write("error: device unauthorized.\n" if devices(device) else "error: no devices/emulators found\n")
        return 1
    command, rest = args[0], " ".join(args[1:])
    if command == "get-state":
        out.write(device.text("state").encode() + b"\n")
    elif command == "root":
        if device.flag("adb_root"):
            (device.home / ".adb-root").write_text("")
        out.write(b"restarting adbd as root\n" if device.flag("adb_root") else b"adbd cannot run as root in production builds\n")
    elif command == "shell":
        answer = device.shell(rest, device.rooted())
        if rest.startswith("find ") and device.flag("cut_list_once") and device.once("cut-list"):
            answer = answer[: len(answer) // 2]
        out.write(answer.replace(b"\n", b"\r\n") if device.flag("old_shell") else answer)
    elif command == "exec-out":
        if not device.flag("exec_out"):
            sys.stderr.write("error: closed\n")
            return 1
        answer = device.shell(rest, device.rooted())
        cut = device.spec.get("drop_after")
        if isinstance(cut, int) and len(answer) > cut and device.once("drop"):
            out.write(answer[:cut])
            return 1
        out.write(answer)
    elif command == "pull":
        source, target = args[1], Path(args[2])
        readable = device.table("files").get(source)  # files any user may read, like /proc/config.gz
        if device.text("lost_at") == source or (device.text("drop_at") == source and device.once("pull-drop")):
            target.write_bytes(b"half")
            (device.home / ".gone").write_text("always" if device.text("lost_at") else "once")
            sys.stderr.write("adb: error: device offline\n")
            return 1
        if isinstance(readable, str):
            data = b"" if device.refuses(source) else (device.home / readable).read_bytes()
        else:
            data = device.stored(source).read_bytes() if device.stored(source).exists() else device.node(source, 0, None) if device.rooted() else b""
        if not data:
            sys.stderr.write(f"adb: error: failed to stat remote object '{source}'\n")
            return 1
        target.write_bytes(data)
    elif command == "reboot" and rest == "bootloader":
        (device.home / ".in-bootloader").write_text("")
    elif command not in ("wait-for-device", "reboot"):
        sys.stderr.write(f"fake adb: unknown command {command}\n")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
