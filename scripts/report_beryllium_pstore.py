#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Verify the Beryllium ramoops window copied from the ArrowOS MP v2.1 DTB."""
import argparse
from pathlib import Path
from verify_beryllium_nvt_dtb import parse_dtb, strings, cells

EXPECTED_REG = [0, 0xB0000000, 0, 0x400000]
EXPECTED_RAMDUMP_REG = [0, 0xAF000000, 0, 0x1000000]
# Required ArrowOS MP v2.1 reserved ranges. The target DTS may split a
# contiguous vendor range into smaller nodes, so validation checks coverage.
ARROWOS_REQUIRED_RANGES = [
    (0x85700000, 0x600000),   # hyp
    (0x85D00000, 0x200000),   # xbl
    (0x85FC0000, 0x4940000),  # removed / secure firmware region
    (0x8AB00000, 0x1400000),  # qseecom
    (0x8BF00000, 0x500000),   # camera
    (0x8C400000, 0x10000),    # IPS firmware
    (0x8C410000, 0x5000),     # IPA GSI
    (0x8C415000, 0x2000),     # GPU
    (0x8C500000, 0x1E00000),  # ADSP
    (0x8E300000, 0x100000),   # WLAN firmware
    (0x8E400000, 0x7800000),  # modem
    (0x95C00000, 0x500000),   # Venus/video
    (0x96100000, 0x800000),   # CDSP
    (0x96900000, 0x200000),   # MBA
    (0x96B00000, 0x1400000),  # SLPI
    (0x97F00000, 0x100000),   # SPSS
    (0x9D400000, 0x2400000),  # bootloader splash framebuffer
    (0xAF000000, 0x1000000),  # ramdump framebuffer
    (0xB0000000, 0x400000),   # ramoops
]
EXPECTED_SIZES = {
    "record-size": 0x40000,
    "console-size": 0x40000,
    "ftrace-size": 0x40000,
    "pmsg-size": 0x200000,
    "ecc-size": 0,
}


def fail(message):
    raise SystemExit("Beryllium ramoops validation: FAIL: " + message)


def count(props, key, default):
    value = cells(props[key], key) if key in props else [default]
    if len(value) != 1 or value[0] not in (1, 2):
        fail("unsupported " + key)
    return value[0]


def number(parts):
    result = 0
    for part in parts:
        result = (result << 32) | part
    return result


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("dtb", type=Path)
args = parser.parse_args()
nodes = parse_dtb(args.dtb.read_bytes())

matches = [
    (path, props) for path, props in nodes.items()
    if "compatible" in props and "ramoops" in strings(props["compatible"])
]
if len(matches) != 1:
    fail(f"expected exactly one ramoops node, found {len(matches)}")

path, props = matches[0]
if path != "/reserved-memory/ramoops@b0000000":
    fail("unexpected ramoops location: " + path)
if cells(props.get("reg", b""), path + ":reg") != EXPECTED_REG:
    fail("reg does not match ArrowOS MP v2.1 0xb0000000 + 4 MiB window")

for key, expected in EXPECTED_SIZES.items():
    value = cells(props.get(key, b""), path + ":" + key)
    if value != [expected]:
        fail(f"{key} mismatch: expected {expected:#x}, got {value}")

parent = nodes.get("/reserved-memory")
if parent is None:
    fail("reserved-memory parent is missing")
address_cells = count(parent, "#address-cells", 2)
size_cells = count(parent, "#size-cells", 1)
stride = address_cells + size_cells
ranges = []
for node_path, node in nodes.items():
    if not node_path.startswith("/reserved-memory/") or node_path.count("/") != 2:
        continue
    if "reg" not in node:
        continue
    values = cells(node["reg"], node_path + ":reg")
    if len(values) % stride:
        fail("malformed reserved range: " + node_path)
    for index in range(0, len(values), stride):
        start = number(values[index:index + address_cells])
        size = number(values[index + address_cells:index + stride])
        if size:
            ranges.append((start, start + size, node_path))

for index, (start, end, name) in enumerate(ranges):
    for other_start, other_end, other_name in ranges[index + 1:]:
        if start < other_end and other_start < end:
            fail(f"reserved ranges overlap: {name} and {other_name}")

for required_start, required_size in ARROWOS_REQUIRED_RANGES:
    required_end = required_start + required_size
    cursor = required_start
    for start, end, _name in sorted(ranges):
        if end <= cursor or start > cursor:
            continue
        cursor = max(cursor, end)
        if cursor >= required_end:
            break
    if cursor < required_end:
        fail(f"ArrowOS reserved range is not fully covered: {required_start:#x}..{required_end:#x}")

if not any(name == path and start == 0xB0000000 and end == 0xB0400000
           for start, end, name in ranges):
    fail("ramoops range is not reserved under /reserved-memory")

ramdump_path = "/reserved-memory/ramdump_fb_region@af000000"
ramdump = nodes.get(ramdump_path)
if ramdump is None:
    fail("ArrowOS ramdump framebuffer reservation is missing")
if "removed-dma-pool" not in strings(ramdump.get("compatible", b"")):
    fail("ramdump framebuffer compatible does not match ArrowOS")
if "no-map" not in ramdump:
    fail("ramdump framebuffer must remain no-map")
if cells(ramdump.get("reg", b""), ramdump_path + ":reg") != EXPECTED_RAMDUMP_REG:
    fail("ramdump framebuffer range does not match ArrowOS MP v2.1")
if not any(name == ramdump_path and start == 0xAF000000 and end == 0xB0000000
           for start, end, name in ranges):
    fail("ramdump framebuffer range is not reserved under /reserved-memory")

print("Beryllium ramoops validation: PASS")
print("ramdump framebuffer: 0xaf000000..0xb0000000 (16 MiB), matching ArrowOS MP v2.1")
print("ramoops: 0xb0000000..0xb0400000 (4 MiB), matching ArrowOS MP v2.1")
print("record/console/ftrace: 256 KiB each; pmsg: 2 MiB; no reserved-range overlap")
print("This enables persistent diagnostics when the 5.15 kernel reaches pstore init; it does not prove boot success.")
