#!/usr/bin/env python3
"""Validate the Beryllium AnyKernel3 ZIP and its embedded kernel+DTB payload."""
import argparse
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
assert dtb[:4] == b"\xd0\x0d\xfe\xed", "DTB has no FDT magic"
assert len(dtb) >= 40, "DTB header is truncated"
total = struct.unpack(">I", dtb[4:8])[0]
assert 40 <= total <= len(dtb), f"invalid FDT totalsize: {total}"

with zipfile.ZipFile(a.zip) as z:
    bad = z.testzip()
    assert bad is None, f"corrupt ZIP member: {bad}"
    names = set(z.namelist())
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
