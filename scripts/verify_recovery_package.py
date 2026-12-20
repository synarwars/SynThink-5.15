#!/usr/bin/env python3
"""Validate the Beryllium AnyKernel3 ZIP and its embedded kernel+DTB payload."""
import argparse
import gzip
import re
import struct
import zipfile
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument("--zip", required=True)
p.add_argument("--kernel", required=True)
p.add_argument("--dtb", required=True)
a = p.parse_args()

kernel = Path(a.kernel).read_bytes()
dtb = Path(a.dtb).read_bytes()
assert kernel[:2] == b"\x1f\x8b", "kernel payload is not gzip"
# Read to EOF so gzip verifies the CRC and uncompressed length, not just magic.
with gzip.open(a.kernel, "rb") as stream:
    # Linux arm64 Image header: magic at offset 0x38 (not an Android boot header).
    image_header = stream.read(64)
    assert len(image_header) == 64, "truncated arm64 Image header"
    assert image_header[56:60] == b"ARM\x64", "not an arm64 Image"
    unpacked_size = len(image_header)
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        unpacked_size += len(chunk)
assert unpacked_size > 0, "empty decompressed kernel"
assert dtb[:4] == b"\xd0\x0d\xfe\xed", "DTB has no FDT magic"
assert len(dtb) >= 40, "DTB header is truncated"
total = struct.unpack(">I", dtb[4:8])[0]
assert 40 <= total <= len(dtb), f"invalid FDT totalsize: {total}"


# Validate the compiled root properties, not only the source DTS. The current
# package is intentionally MP v2.1 only; do not infer support for other boards.
def root_properties(blob):
    header = struct.unpack_from(">10I", blob)
    _, total, off_struct, off_strings, _, version, last, _, size_strings, size_struct = header
    assert version >= 17 and last <= 17, "unsupported FDT version"
    assert 40 <= off_struct <= total and off_struct + size_struct <= total
    assert 40 <= off_strings <= total and off_strings + size_strings <= total
    # FDT blocks must be aligned and must not overlap. The reserve map is
    # terminated by a pair of zero u64 values before the structure block.
    off_reserve = header[4]
    assert off_struct % 4 == 0 and off_reserve % 8 == 0, "unaligned FDT block"
    assert 40 <= off_reserve < total, "invalid FDT reserve map offset"
    assert off_struct + size_struct <= off_strings or off_strings + size_strings <= off_struct, "overlapping FDT blocks"
    reserve_end = off_reserve
    while reserve_end + 16 <= total:
        address, size = struct.unpack_from(">QQ", blob, reserve_end)
        reserve_end += 16
        if address == 0 and size == 0:
            break
    else:
        raise AssertionError("unterminated FDT reserve map")
    assert reserve_end <= off_struct or off_struct + size_struct <= off_reserve, "reserve map overlaps structure"
    assert reserve_end <= off_strings or off_strings + size_strings <= off_reserve, "reserve map overlaps strings"
    strings = blob[off_strings:off_strings + size_strings]
    pos, end, depth = off_struct, off_struct + size_struct, 0
    props = {}
    root_seen = False
    while pos + 4 <= end:
        token = struct.unpack_from(">I", blob, pos)[0]
        pos += 4
        if token == 1:  # FDT_BEGIN_NODE
            stop = blob.find(b"\0", pos, end)
            assert stop >= 0, "unterminated FDT node"
            if depth == 0:
                assert not root_seen, "multiple FDT root nodes"
                assert stop == pos, "invalid root node name"
                root_seen = True
            pos = (stop + 4) & ~3
            depth += 1
        elif token == 2:  # FDT_END_NODE
            depth -= 1
            assert depth >= 0, "unbalanced FDT nodes"
        elif token == 3:  # FDT_PROP
            assert depth > 0 and pos + 8 <= end, "invalid FDT property"
            length, nameoff = struct.unpack_from(">II", blob, pos)
            pos += 8
            assert pos + length <= end and nameoff < len(strings)
            stop = strings.find(b"\0", nameoff)
            assert stop >= 0, "unterminated FDT property name"
            name = strings[nameoff:stop].decode("ascii")
            if depth == 1:
                assert name not in props, "duplicate root property"
                props[name] = blob[pos:pos + length]
            pos = (pos + length + 3) & ~3
        elif token == 4:  # FDT_NOP
            continue
        elif token == 9:  # FDT_END
            assert root_seen and depth == 0, "missing or unbalanced FDT root"
            return props
        else:
            raise AssertionError(f"unexpected FDT token {token}")
    raise AssertionError("missing FDT_END")

root = root_properties(dtb)
assert root.get("compatible") == b"xiaomi,beryllium\0qcom,sdm845\0", "wrong DTB compatible"
assert root.get("qcom,board-id") == struct.pack(">II", 69, 0), "wrong board-id (expected MP v2.1)"
assert root.get("qcom,msm-id") == struct.pack(">II", 321, 0x20001), "wrong msm-id"

with zipfile.ZipFile(a.zip) as z:
    bad = z.testzip()
    assert bad is None, f"corrupt ZIP member: {bad}"
    members = z.namelist()
    names = set(members)
    assert len(names) == len(members), "duplicate ZIP member names"
    for name in members:
        parts = name.rstrip("/").split("/")
        assert name and not name.startswith("/") and "\\" not in name, "unsafe ZIP member path"
        assert all(part not in ("", ".", "..") for part in parts), "unsafe ZIP member path"
    assert "anykernel.sh" in names and "Image.gz-dtb" in names
    assert "Image.gz" not in names, "unexpected legacy Image.gz member"
    payload = z.read("Image.gz-dtb")
    assert payload == kernel + dtb, "packaged Image.gz-dtb is not exact kernel+DTB concatenation"
    sh = z.read("anykernel.sh").decode("utf-8")
    for token in ("device.name1=beryllium", "device.name2=Pocophone F1",
                  "BLOCK=boot", "IS_SLOT_DEVICE=0", "do.devicecheck=1",
                  "do.systemless=1", "do.modules=0", "NO_MAGISK_CHECK=1;"):
        assert token in sh, f"missing installer setting: {token}"
    active = "\n".join(line for line in sh.splitlines()
                        if not line.lstrip().startswith("#"))
    assert len(re.findall(r"(?m)^\s*dump_boot\s*;", active)) == 1
    assert len(re.findall(r"(?m)^\s*write_boot\s*;", active)) == 1
    assert not re.search(r"(?m)^\s*(split_boot|flash_boot)\s*;", active)
    assert not re.search(r"(?m)^\s*BLOCK\s*=\s*(vendor_boot|vendor_kernel_boot|init_boot|dtbo)\s*;", active)
print("Recovery ZIP, boot-only installer, and exact Image.gz-dtb Beryllium payload: OK")
