#!/usr/bin/env python3
"""Read what a maker's kernel file tells about a device, when nobody published its source.

Usage:
  python3 scripts/kernel_facts.py IMAGE [--find WORD ...] [--out FOLDER] [--json]

IMAGE is a boot.img or recovery.img from the backup or the maker's firmware, or a kernel file taken
from one. --find looks for names in the kernel, such as a touch or screen chip from the device report.
--out writes the unpacked kernel, its settings and its hardware descriptions into a new folder.

It only reads the image: no device, no network. See references/port/reading-a-kernel.md for the next steps.

Exit code: 0 facts were found; 1 no kernel could be unpacked; 2 wrong arguments.
"""
from __future__ import annotations

import argparse
import bz2
import json
import lzma
import re
import struct
import sys
import zlib
from pathlib import Path
from typing import NamedTuple

sys.dont_write_bytecode = True  # no build leftovers in the skill folder
import _shared as shared  # noqa: E402

BANNER = re.compile(rb"Linux version (\d+\.\d+[^\s\0]*) \(([^\s\0)]*)\)[^\n\0]{0,300}")
DTB_MAGIC = b"\xd0\x0d\xfe\xed"
LZ4_LEGACY = b"\x02\x21\x4c\x18"
LZO = b"\x89LZO\x00\x0d\x0a\x1a\x0a"
MEDIATEK = b"\x88\x16\x88\x58"
LIMIT = 256 << 20  # no unpacked kernel is larger; a damaged file must not fill the memory
FOUND_AT_MOST = 40
# Settings that Google's own list for a new device first asked for with that Android version
# (android.googlesource.com/kernel/configs, read 2026-12-30). A missing one is work, not a verdict.
ASKED_FOR = (
    ("8.1", "CONFIG_SECURITY_SELINUX", "access rules"),
    ("8.1", "CONFIG_SECCOMP", "fences around media programs"),
    ("8.1", "CONFIG_ANDROID_BINDER_DEVICES", "three channels between programs instead of one"),
    ("9", "CONFIG_SECCOMP_FILTER", "fences around apps"),
    ("9", "CONFIG_CGROUP_BPF", "network rules for each app, on kernel 4.9 and newer; a must from Android 12"),
    ("10", "CONFIG_QFMT_V2", "counting storage for each app"),
    ("11", "CONFIG_PSI", "noticing that memory runs short"),
)


class Unpacked(NamedTuple):
    kernel: bytes
    how: str  # "" when nothing could be unpacked


class Tree(NamedTuple):
    offset: int
    blob: bytes
    model: str
    compatible: list[str]


def boot_parts(image: bytes) -> tuple[dict[str, shared.Json], bytes]:
    """The header's facts, and the kernel part. A file without the header is taken as the kernel."""
    if image[:8] != b"ANDROID!" or len(image) < 1632:
        return {}, image
    version = struct.unpack_from("<I", image, 40)[0]
    if version in (3, 4):
        kernel_size, ramdisk_size = struct.unpack_from("<2I", image, 8)
        page, second_size, tree_size = 4096, 0, 0
        command_line = image[44:1580]
    else:
        kernel_size, _kernel_at, ramdisk_size, _ramdisk_at, second_size, _second_at, _tags_at, page, tree_size = struct.unpack_from("<9I", image, 8)
        command_line = image[64:576]
        version = version if version in (1, 2) else 0
        tree_size = tree_size if version == 0 and tree_size > 2 else 0  # Qualcomm's own field
    if page not in (2048, 4096, 8192, 16384, 32768, 65536, 131072):
        return {}, image
    facts: dict[str, shared.Json] = {
        "header_version": version,
        "page_size": page,
        "kernel_size": kernel_size,
        "ramdisk_size": ramdisk_size,
        "second_size": second_size,
        "device_tree_size": tree_size,
        "command_line": command_line.split(b"\0")[0].decode("ascii", errors="replace"),
    }
    return facts, image[page : page + kernel_size]


def lz4_block(block: bytes) -> bytes:
    """One block of the LZ4 format. Android's 64-bit kernels often use it, and Python has no reader."""
    out = bytearray()
    at, end = 0, len(block)
    while at < end:
        token = block[at]
        at += 1
        count = token >> 4
        if count == 15:
            while True:
                count += block[at]
                at += 1
                if block[at - 1] != 255:
                    break
        out += block[at : at + count]
        at += count
        if at >= end:
            break
        back = block[at] | block[at + 1] << 8
        at += 2
        count = (token & 15) + 4
        if count == 19:
            while True:
                count += block[at]
                at += 1
                if block[at - 1] != 255:
                    break
        if not 0 < back <= len(out):
            raise ValueError("damaged LZ4 data")
        start = len(out) - back
        if back >= count:
            out += out[start : start + count]
        else:
            piece = bytes(out[start:])
            out += (piece * (count // back + 1))[:count]
        if len(out) > LIMIT:
            raise ValueError("too large")
    return bytes(out)


def lz4(data: bytes) -> bytes:
    parts: list[bytes] = []
    at = 4
    while at + 4 <= len(data):
        size = struct.unpack_from("<I", data, at)[0]
        if not 0 < size <= len(data) - at - 4 or size > 9 << 20:
            break  # the end: what follows is padding or a hardware description
        parts.append(lz4_block(data[at + 4 : at + 4 + size]))
        at += 4 + size
    return b"".join(parts)


def unpack_with(name: str, data: bytes) -> bytes:
    if name == "gzip":
        return zlib.decompressobj(31).decompress(data, LIMIT)
    if name == "bzip2":
        return bz2.BZ2Decompressor().decompress(data, LIMIT)
    if name == "LZ4":
        return lz4(data)
    return lzma.LZMADecompressor().decompress(data, LIMIT)


def unpack_from(part: bytes, name: str, magic: bytes) -> bytes:
    at = part.find(magic)
    while at != -1:
        try:
            kernel = unpack_with(name, part[at:])
        except (zlib.error, lzma.LZMAError, OSError, EOFError, ValueError, IndexError):
            kernel = b""
        if BANNER.search(kernel):
            return kernel
        at = part.find(magic, at + 1)
    return b""


def unpack(part: bytes) -> Unpacked:
    """The kernel itself, whichever way it was packed. Ready only when its version line is inside."""
    kernel = unpack_from(part, "LZ4", LZ4_LEGACY)  # first: LZ4 can leave the version line readable in the packed file
    if kernel:
        return Unpacked(kernel, "LZ4")
    if BANNER.search(part):
        return Unpacked(part, "not packed")
    for name, magic in (("gzip", b"\x1f\x8b\x08"), ("xz", b"\xfd7zXZ\x00"), ("lzma", b"\x5d\x00\x00"), ("bzip2", b"BZh9")):
        kernel = unpack_from(part, name, magic)
        if kernel:
            return Unpacked(kernel, name)
    return Unpacked(b"", "")


def settings(kernel: bytes) -> bytes:
    """The kernel's own settings, when it was built to carry them (CONFIG_IKCONFIG)."""
    at = kernel.find(b"IKCFG_ST\x1f\x8b\x08")
    if at == -1:
        return b""
    try:
        return zlib.decompressobj(31).decompress(kernel[at + 8 :], 4 << 20)
    except zlib.error:
        return b""


def words_of(raw: bytes) -> list[str]:
    return [one.decode("ascii", errors="replace") for one in raw.split(b"\0") if one]


def top_of_tree(blob: bytes) -> tuple[str, list[str]]:
    """The model and the compatible list at the top of a hardware description."""
    _magic, size, structure, names = struct.unpack_from(">4I", blob)
    model, compatible = "", list[str]()
    at, depth = structure, 0
    while at + 4 <= size:
        token = struct.unpack_from(">I", blob, at)[0]
        at += 4
        if token == 1:  # a part begins
            depth += 1
            if depth > 1:
                break
            at = (blob.index(b"\0", at) + 4) & ~3
        elif token == 3:  # a property
            length, name_at = struct.unpack_from(">2I", blob, at)
            name = blob[names + name_at : blob.index(b"\0", names + name_at)]
            value = blob[at + 8 : at + 8 + length]
            if name == b"model":
                model = " ".join(words_of(value))
            elif name == b"compatible":
                compatible = words_of(value)
            at = (at + 8 + length + 3) & ~3
        elif token != 4:
            break
    return model, compatible


def trees(data: bytes) -> list[Tree]:
    """Every hardware description (device tree) in the file. Newer kernels keep pins and chips in there."""
    found: list[Tree] = []
    at = data.find(DTB_MAGIC)
    while at != -1:
        step = 4
        if at + 40 <= len(data):
            size, structure, names, _reserved, version = struct.unpack_from(">5I", data, at + 4)
            if 40 <= size <= len(data) - at and structure < size and names < size and version in (16, 17):
                try:
                    model, compatible = top_of_tree(data[at : at + size])
                except (ValueError, struct.error):
                    model, compatible = "", []
                if model or compatible:
                    found.append(Tree(at, data[at : at + size], model, compatible))
                    step = size
        at = data.find(DTB_MAGIC, at + step)
    return found


def has_names(kernel: bytes) -> bool:
    """Whether the kernel carries its list of function names (kallsyms)."""
    return b"".join(b"%d\0" % digit for digit in range(10)) in kernel


def texts_with(kernel: bytes, word: str) -> list[str]:
    pattern = re.compile(rb"[\x20-\x7e]*" + re.escape(word.encode()) + rb"[\x20-\x7e]*", re.IGNORECASE)
    seen: dict[str, None] = {}
    for match in pattern.finditer(kernel):
        seen[match.group().decode("ascii").strip()[:160]] = None
        if len(seen) == FOUND_AT_MOST:
            break
    return list(seen)


def missing_for(config: str) -> list[dict[str, shared.Json]]:
    rows: list[dict[str, shared.Json]] = []
    for android, name, what in ASKED_FOR:
        value = re.search(rf"^{name}=(.*)$", config, flags=re.MULTILINE)
        enough = value and (name != "CONFIG_ANDROID_BINDER_DEVICES" or "hwbinder" in value.group(1))
        if not enough:
            rows.append({"from_android": android, "setting": name, "what_for": what})
    return rows


def write_out(folder: Path, kernel: bytes, config: bytes, found: list[Tree]) -> list[str]:
    folder.mkdir(parents=True)
    names = ["kernel.bin"]
    (folder / "kernel.bin").write_bytes(kernel)
    if config:
        names.append("kernel.config")
        (folder / "kernel.config").write_bytes(config)
    for number, tree in enumerate(found, 1):
        names.append(f"hardware-{number}.dtb")
        (folder / names[-1]).write_bytes(tree.blob)
    return names


def next_step(has_config: bool, named: bool, found: list[Tree]) -> str:
    steps: list[str] = []
    if found:
        steps.append("Turn the hardware description into text with dtc (--out writes it): it names chips, addresses and pins.")
    if not has_config:
        steps.append("This kernel doesn't carry its settings. On the running device, look for /proc/config.gz.")
    steps.append("Give the functions their names back and read the drivers." if named else "The function names are left out, so reading drivers takes longer: start from the texts that --find shows.")
    return " ".join([*steps, "How: references/port/reading-a-kernel.md."])


def main() -> int:
    parser = argparse.ArgumentParser(description="Read what a maker's kernel file tells about a device.")
    parser.add_argument("image", metavar="IMAGE", help="boot.img, recovery.img or a kernel file")
    parser.add_argument("--find", metavar="WORD", nargs="+", default=[], help="names to look for in the kernel")
    parser.add_argument("--out", metavar="FOLDER", help="a new folder for the unpacked parts")
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args()
    try:
        image = Path(args.image).read_bytes()
    except OSError as problem:
        parser.error(f"can't read the image: {problem}")
    if args.out and Path(args.out).exists():
        parser.error(f"{args.out} exists already; name a new folder")
    header, part = boot_parts(image)
    unpacked = unpack(part)
    banner = BANNER.search(unpacked.kernel)
    if not banner:
        packed = "It is packed with LZO, which Python can't read: unpack it with the lzop program and give me the result." if LZO in part else "Is it a boot image or a kernel? Encrypted and damaged files look like this too."
        print(json.dumps({"state": "no-kernel", "header": header, "note": packed}, indent=2) if args.json else f"No kernel found in {args.image}. {packed}")
        return 1
    config = settings(unpacked.kernel)
    found = trees(image)
    result: dict[str, shared.Json] = {
        "state": "found",
        "header": header,
        "mediatek_header": part[:4] == MEDIATEK,
        "packed_as": unpacked.how,
        "bits": 64 if b"ARM\x64" in unpacked.kernel[56:60] else 32,
        "version": banner.group(1).decode("ascii", errors="replace"),
        "built_by": banner.group(2).decode("ascii", errors="replace"),
        "banner": banner.group().decode("ascii", errors="replace").strip(),
        "carries_settings": bool(config),
        "function_names": has_names(unpacked.kernel),
        "hardware_descriptions": [{"offset": tree.offset, "model": tree.model, "compatible": list[shared.Json](tree.compatible)} for tree in found],
        "missing_settings": list[shared.Json](missing_for(config.decode("ascii", errors="replace"))) if config else None,
        "texts": {word: list[shared.Json](texts_with(unpacked.kernel, word)) for word in args.find},
        "next": next_step(bool(config), has_names(unpacked.kernel), found),
    }
    if args.out:
        result["written"] = list[shared.Json](write_out(Path(args.out), unpacked.kernel, config, found))
    if args.json:
        print(json.dumps(result, indent=2))
        return 0
    print(f"Kernel          {result['banner']}")
    print(f"                {result['bits']}-bit, packed: {unpacked.how}, built by {result['built_by']} (search for this name: it finds firmware from the same factory)")
    print(f"Settings        {'inside' if config else 'not inside'}")
    print(f"Function names  {'inside' if result['function_names'] else 'not inside'}")
    print(f"Hardware        {len(found)} descriptions" + "".join(f"\n  {tree.model or '(no model)'}: {', '.join(tree.compatible)}" for tree in found[:8]))
    for row in missing_for(config.decode("ascii", errors="replace")) if config else []:
        print(f"Missing for Android {row['from_android']} and newer: {row['setting']} ({row['what_for']})")
    for word in args.find:
        lines = texts_with(unpacked.kernel, word)
        print(f"'{word}': {len(lines)}{' or more' if len(lines) == FOUND_AT_MOST else ''} texts" + "".join(f"\n  {line}" for line in lines[:12]))
    print(f"Next            {result['next']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
