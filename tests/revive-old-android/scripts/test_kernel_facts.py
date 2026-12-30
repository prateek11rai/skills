"""Reading a maker's kernel file. All images are made here; none is a real maker's."""
from __future__ import annotations

import bz2
import gzip
import json
import lzma
import struct
import sys
import tempfile
import unittest
from pathlib import Path

import helpers

sys.path.insert(0, str(helpers.SCRIPTS))
import kernel_facts

BANNER = b"Linux version 3.18.19 (factory@exampleboard-07) (gcc version 4.9.x (GCC) ) #1 SMP PREEMPT Thu Jan 2 03:04:05 CST 2016\n\0"
CONFIG = b"CONFIG_SECURITY_SELINUX=y\nCONFIG_SECCOMP=y\nCONFIG_ANDROID_BINDER_DEVICES=\"binder\"\n# CONFIG_PSI is not set\n"
NAMES = b"".join(b"%d\0" % digit for digit in range(10))
NOISE = helpers.disk_bytes()[:90000]


def text_cell(value: bytes) -> bytes:
    return value + bytes(-len(value) % 4)


def tree(model: bytes = b"Example Tab 8", compatible: bytes = b"example,tab8\0example,chip9") -> bytes:
    """The smallest hardware description: a root with a model and a compatible list."""
    names = b"model\0compatible\0"
    body = struct.pack(">I", 1) + bytes(4)
    for at, value in ((0, model + b"\0"), (6, compatible + b"\0")):
        body += struct.pack(">3I", 3, len(value), at) + text_cell(value)
    body += struct.pack(">2I", 2, 9)
    structure = 40 + 16
    size = structure + len(body) + len(names)
    return struct.pack(">10I", 0xD00DFEED, size, structure, structure + len(body), 40, 17, 16, 0, len(names), len(body)) + bytes(16) + body + names


def kernel(config: bool = True, names: bool = True, bits: int = 32) -> bytes:
    start = bytes(56) + (b"ARM\x64" if bits == 64 else bytes(4)) + bytes(4)
    return start + NOISE + BANNER + b"touch: gslX680 reset failed\0lcd: example-panel-7\0" + (b"IKCFG_ST" + gzip.compress(CONFIG) + b"IKCFG_ED" if config else b"") + (NAMES if names else b"") + bytes(5000)


def lz4_legacy(data: bytes) -> bytes:
    """Packs in the simplest way the format allows: everything as it is, and one long repeat at the end."""
    zeros = len(data) - len(data.rstrip(b"\0"))
    plain = data[: len(data) - zeros + 1]
    repeat = zeros - 1 - 5  # the last five bytes stay as they are, as the format asks
    rest = len(plain) - 15
    block = b"\xff" + b"\xff" * (rest // 255) + bytes([rest % 255]) + plain + b"\x01\x00"
    more = repeat - 4 - 15
    block += b"\xff" * (more // 255) + bytes([more % 255]) + b"\x50" + bytes(5)
    return b"\x02\x21\x4c\x18" + struct.pack("<I", len(block)) + block


def boot(part: bytes, page: int = 2048, tail: bytes = b"") -> bytes:
    header = b"ANDROID!" + struct.pack("<10I", len(part), 0x10008000, 1000, 0x11000000, 0, 0, 0x10000100, page, 0, 0) + bytes(16) + b"console=null androidboot.hardware=example\0"
    return header.ljust(page, b"\0") + part + bytes(-len(part) % page) + bytes(page) + tail


class KernelFacts(unittest.TestCase):
    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory()
        self.home = Path(self.scratch.name).resolve()

    def tearDown(self) -> None:
        self.scratch.cleanup()

    def ask(self, image: bytes, *more: str) -> tuple[int, dict[str, object]]:
        (self.home / "boot.img").write_bytes(image)
        done = helpers.run_script("kernel_facts.py", str(self.home / "boot.img"), "--json", *more)
        self.assertEqual(done.stderr, "")
        found = json.loads(done.stdout)
        self.assertIsInstance(found, dict)
        return done.returncode, found

    def test_every_way_of_packing(self) -> None:
        plain = kernel()
        ways = {"not packed": plain, "gzip": b"\x00" * 700 + gzip.compress(plain), "xz": lzma.compress(plain), "lzma": lzma.compress(plain, format=lzma.FORMAT_ALONE), "bzip2": bz2.compress(plain), "LZ4": lz4_legacy(plain)}
        for how, part in ways.items():
            with self.subTest(how):
                got = kernel_facts.unpack(part)
                self.assertEqual(got.how, how)
                self.assertEqual(got.kernel[: len(plain)], plain)

    def test_facts_of_an_old_tablet(self) -> None:
        code, found = self.ask(boot(b"\x88\x16\x88\x58" + bytes(508) + gzip.compress(kernel(config=False))), "--find", "GSLX", "nothing-like-it")
        self.assertEqual(code, 0)
        self.assertEqual((found["version"], found["built_by"], found["bits"]), ("3.18.19", "factory@exampleboard-07", 32))
        self.assertTrue(found["mediatek_header"])
        self.assertTrue(found["function_names"])
        self.assertFalse(found["carries_settings"])
        self.assertIsNone(found["missing_settings"], "unknown isn't the same as missing")
        self.assertEqual(found["texts"], {"GSLX": ["touch: gslX680 reset failed"], "nothing-like-it": []})
        self.assertEqual(found["header"]["command_line"], "console=null androidboot.hardware=example")
        self.assertIn("/proc/config.gz", str(found["next"]))

    def test_hardware_description_and_settings(self) -> None:
        folder = self.home / "parts"
        code, found = self.ask(boot(gzip.compress(kernel(bits=64)) + tree(), tail=tree(b"Example Tab 8 rev 2")), "--out", str(folder))
        self.assertEqual((code, found["bits"]), (0, 64))
        self.assertEqual([one["model"] for one in found["hardware_descriptions"]], ["Example Tab 8", "Example Tab 8 rev 2"])
        self.assertEqual(found["hardware_descriptions"][0]["compatible"], ["example,tab8", "example,chip9"])
        missing = {row["setting"]: row["from_android"] for row in found["missing_settings"]}
        self.assertNotIn("CONFIG_SECCOMP", missing)
        self.assertEqual(missing["CONFIG_ANDROID_BINDER_DEVICES"], "8.1", "one channel isn't three")
        self.assertEqual(missing["CONFIG_PSI"], "11")
        self.assertEqual(sorted(path.name for path in folder.iterdir()), ["hardware-1.dtb", "hardware-2.dtb", "kernel.bin", "kernel.config"])
        self.assertEqual((folder / "hardware-1.dtb").read_bytes(), tree())
        self.assertEqual((folder / "kernel.config").read_bytes(), CONFIG)

    def test_newer_header(self) -> None:
        part = gzip.compress(kernel())
        header = b"ANDROID!" + struct.pack("<4I", len(part), 500, 0, 1580) + bytes(16) + struct.pack("<I", 3)
        code, found = self.ask(header.ljust(4096, b"\0") + part)
        self.assertEqual((code, found["header"]["header_version"], found["version"]), (0, 3, "3.18.19"))

    def test_no_kernel_is_said_plainly(self) -> None:
        for image, word in ((NOISE, "Encrypted"), (boot(b"\x89LZO\x00\x0d\x0a\x1a\x0a" + NOISE), "lzop"), (b"", "Encrypted"), (boot(gzip.compress(kernel())[:3000]), "Encrypted")):
            code, found = self.ask(image)
            self.assertEqual((code, found["state"]), (1, "no-kernel"))
            self.assertIn(word, str(found["note"]))

    def test_damaged_parts_do_no_harm(self) -> None:
        broken = bytearray(tree())
        broken[8:12] = struct.pack(">I", len(broken) - 2)
        self.assertEqual(kernel_facts.trees(bytes(broken) + b"\xd0\x0d\xfe\xed"), [])
        with self.assertRaises((ValueError, IndexError)):
            kernel_facts.lz4_block(b"\x10A\x09\x00\x00")

    def test_an_existing_folder_is_left_alone(self) -> None:
        (self.home / "boot.img").write_bytes(boot(gzip.compress(kernel())))
        done = helpers.run_script("kernel_facts.py", str(self.home / "boot.img"), "--out", str(self.home))
        self.assertEqual(done.returncode, 2)
        self.assertEqual([path.name for path in self.home.iterdir()], ["boot.img"])


if __name__ == "__main__":
    unittest.main()
