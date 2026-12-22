#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Validate the recovery ZIP and exact ordered five-DTB kernel payload."""
import argparse
import gzip
import re
import struct
import zipfile
from pathlib import Path

EXPECTED = [
    ((60, 0), (321, 0x20000)),
    ((60, 0), (321, 0x20001)),
    ((61, 0), (321, 0x20001)),
    ((62, 0), (321, 0x20001)),
    ((69, 0), (321, 0x20001)),
]
p = argparse.ArgumentParser()
p.add_argument("--zip", required=True)
p.add_argument("--kernel", required=True)
p.add_argument("--dtb", action="append", required=True)
a = p.parse_args()
kernel = Path(a.kernel).read_bytes()
dtbs = [Path(x).read_bytes() for x in a.dtb]
assert len(dtbs) == 5, f"expected five DTBs, found {len(dtbs)}"
assert kernel[:2] == bytes([31, 139]), "kernel is not gzip"
with gzip.open(a.kernel, "rb") as stream:
    header = stream.read(64)
    assert len(header) == 64 and header[56:60] == b"ARM" + bytes([0x64]), "not an arm64 Image"
    for _ in iter(lambda: stream.read(1024 * 1024), b""):
        pass

def root_props(blob):
    assert len(blob) >= 40 and blob[:4] == bytes.fromhex("d00dfeed"), "invalid FDT"
    h = struct.unpack(">10I", blob[:40])
    total, off_struct, off_strings = h[1], h[2], h[3]
    assert 40 <= total <= len(blob)
    strings = blob[off_strings:off_strings+h[8]]
    st = blob[off_struct:off_struct+h[9]]
    pos, depth, props = 0, 0, {}
    while pos + 4 <= len(st):
        token = struct.unpack_from(">I", st, pos)[0]; pos += 4
        if token == 1:
            end = st.find(bytes([0]), pos); assert end >= 0
            pos = (end + 4) & ~3; depth += 1
        elif token == 2:
            depth -= 1
        elif token == 3:
            length, nameoff = struct.unpack_from(">II", st, pos); pos += 8
            end = strings.find(bytes([0]), nameoff); assert end >= 0
            if depth == 1: props[strings[nameoff:end].decode()] = st[pos:pos+length]
            pos = (pos + length + 3) & ~3
        elif token == 4:
            continue
        elif token == 9:
            return props
        else:
            raise AssertionError(f"unknown FDT token {token}")
    raise AssertionError("missing FDT_END")

actual = []
for blob in dtbs:
    props = root_props(blob)
    board = struct.unpack(">II", props["qcom,board-id"])
    msm = struct.unpack(">II", props["qcom,msm-id"])
    actual.append((board, msm))
assert actual == EXPECTED, f"wrong DTB identities/order: {actual}"
with zipfile.ZipFile(a.zip) as z:
    assert z.testzip() is None, "corrupt ZIP member"
    names = z.namelist()
    assert len(names) == len(set(names)), "duplicate ZIP member names"
    assert "anykernel.sh" in names and "Image.gz-dtb" in names and "Image.gz" not in names
    assert z.read("Image.gz-dtb") == kernel + b"".join(dtbs), "Image.gz-dtb is not kernel + five DTBs"
    sh = z.read("anykernel.sh").decode()
    for token in ("device.name1=beryllium", "BLOCK=/dev/block/by-name/boot", "do.systemless=1", "NO_MAGISK_CHECK=1;", "dump_boot;", "write_boot;"):
        assert token in sh, f"missing installer setting: {token}"
    active = "\n".join(line for line in sh.splitlines() if not line.lstrip().startswith("#"))
    assert not re.search(r"(?m)^\\s*BLOCK=boot\\s*;?$", active), "installer uses a bare partition name instead of a device path"
    assert len(re.findall(r"(?m)^\s*dump_boot\s*;", active)) == 1
    assert len(re.findall(r"(?m)^\s*write_boot\s*;", active)) == 1
print("Recovery ZIP and exact ordered five-DTB Image.gz-dtb payload: OK")
