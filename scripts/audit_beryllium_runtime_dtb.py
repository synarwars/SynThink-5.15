#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Inventory the actual compiled DTB; does not certify hardware compatibility."""
import argparse
from pathlib import Path
from verify_beryllium_nvt_dtb import parse_dtb, cells, strings

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("dtb", type=Path)
args = p.parse_args()
nodes = parse_dtb(args.dtb.read_bytes())

def status(props):
    return ",".join(strings(props["status"])) if "status" in props else "okay"

def cellcount(props, key, default):
    v = cells(props[key], key) if key in props else [default]
    if len(v) != 1 or v[0] not in (1, 2):
        raise SystemExit("Unsupported " + key)
    return v[0]

def number(v):
    n = 0
    for c in v:
        n = (n << 32) | c
    return n

root = nodes.get("/", {})
for key in ("qcom,board-id", "qcom,msm-id"):
    print(key, cells(root[key], key) if key in root else "absent")
mem = nodes.get("/reserved-memory", {})
ac = cellcount(mem, "#address-cells", 2)
sc = cellcount(mem, "#size-cells", 1)
ranges = []
for path, props in nodes.items():
    if not path.startswith("/reserved-memory/") or path.count("/") != 2:
        continue
    if status(props) not in ("okay", "ok") or "reg" not in props:
        continue
    reg = cells(props["reg"], path)
    stride = ac + sc
    if len(reg) % stride:
        raise SystemExit("Malformed reserved-memory reg: " + path)
    for i in range(0, len(reg), stride):
        start = number(reg[i:i+ac])
        size = number(reg[i+ac:i+stride])
        print("reserved", path, hex(start), hex(size))
        if size:
            ranges.append((start, start + size, path))
for i, (a, b, path) in enumerate(ranges):
    for c, d, other in ranges[i+1:]:
        if a < d and c < b:
            print("WARNING overlapping reserved ranges:", path, other)
for path, props in nodes.items():
    compat = strings(props["compatible"]) if "compatible" in props else []
    if "ramoops" in compat or any("gpu" in c or "panel" in c or "kgsl" in c or "adreno" in c for c in compat):
        print("device", path, "status", status(props), "compatible", ",".join(compat))
        if "ramoops" in compat:
            for key in ("reg", "memory-region", "record-size", "console-size", "pmsg-size"):
                if key in props:
                    print(" ", key, [hex(v) for v in cells(props[key], key)])
# Firmware names are requests, not proof that vendor contains the files.
firmware = {}
for path, props in nodes.items():
    if "firmware-name" in props:
        for name in strings(props["firmware-name"]):
            firmware.setdefault(name, []).append(path)
for name, paths in sorted(firmware.items()):
    print("firmware-request", name, "nodes", ",".join(paths))
print("Check firmware paths against the actual ROM vendor; no blobs are installed by this audit.")
print("Inventory only: vendor ABI, panel sequencing and RAM persistence require device validation.")
