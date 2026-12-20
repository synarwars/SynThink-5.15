#!/usr/bin/env python3
"""Synthetic boot-header regression tests; no device images or flashing."""
import hashlib
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inspect_android_boot_v01 import inspect
from compare_android_boot_v01 import compare


class BootHeaderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "boot.img"

    def image(self, version):
        page = 4096
        data = bytearray(page * 3)
        data[:8] = b"ANDROID!"
        struct.pack_into("<9I", data, 8, 3, 0x8000, 4, 0x1000000,
                         0, 0, 0, page, version)
        data[48:53] = b"test\0"
        data[64:69] = b"test\0"
        data[page:page+3] = b"ker"
        data[page*2:page*2+4] = b"init"
        if version == 1:
            struct.pack_into("<IQI", data, 1632, 0, 0, 1648)
        return data

    def test_v0_v1(self):
        for version in (0, 1):
            with self.subTest(version=version):
                self.path.write_bytes(self.image(version))
                result = inspect(self.path)
                self.assertEqual(result["header_version"], version)
                self.assertEqual(result["parts"]["ramdisk"]["offset"], 8192)
                self.assertEqual(result["parts"]["kernel"]["sha256"],
                                 hashlib.sha256(b"ker").hexdigest())
                self.assertEqual(result["cmdline"], "test")

    def test_truncated_payload(self):
        self.path.write_bytes(self.image(0)[:8193])
        with self.assertRaises(ValueError):
            inspect(self.path)

    def test_compare(self):
        self.path.write_bytes(self.image(0))
        other = self.path.with_name("other.img")
        data = self.image(0)
        data[4096] ^= 1
        other.write_bytes(data)
        fields = compare(self.path, other)["comparison"]
        self.assertFalse(fields["kernel"]["same_payload"])
        self.assertTrue(fields["ramdisk"]["same_payload"])

    def test_header_contract_differences(self):
        self.path.write_bytes(self.image(0))
        other = self.path.with_name("other.img")
        data = self.image(0)
        struct.pack_into("<I", data, 12, 0x9000)
        data[64:69] = b"test2"
        other.write_bytes(data)
        fields = compare(self.path, other)["comparison"]
        self.assertFalse(fields["load_addresses"]["equal"])
        self.assertFalse(fields["cmdline"]["equal"])
        self.assertTrue(fields["kernel"]["same_payload"])
        self.assertTrue(fields["ramdisk"]["same_payload"])

    def test_v1_recovery_dtbo_bounds(self):
        data = self.image(1)
        struct.pack_into("<IQI", data, 1632, 4, len(data) + 4096, 1648)
        self.path.write_bytes(data)
        with self.assertRaises(ValueError):
            inspect(self.path)

    def test_v1_recovery_dtbo_payload(self):
        data = self.image(1)
        offset = len(data)
        data.extend(b"dtbo")
        struct.pack_into("<IQI", data, 1632, 4, offset, 1648)
        self.path.write_bytes(data)
        dtbo = inspect(self.path)["recovery_dtbo"]
        self.assertEqual(dtbo["sha256"], hashlib.sha256(b"dtbo").hexdigest())


if __name__ == "__main__":
    unittest.main()
