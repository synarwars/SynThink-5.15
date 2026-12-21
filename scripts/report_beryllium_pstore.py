#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Report whether the built DTB exposes a ramoops console; never invent RAM."""
import argparse
from pathlib import Path
from verify_beryllium_nvt_dtb import parse_dtb, strings, cells

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("dtb", type=Path)
args = p.parse_args()
nodes = parse_dtb(args.dtb.read_bytes())
found = False
for path, props in nodes.items():
    if "compatible" not in props or "ramoops" not in strings(props["compatible"]):
        continue
    found = True
    print("ramoops node:", path)
    status = strings(props["status"])[0] if "status" in props else "okay"
    print("  effective node status:", status)
    for name in ("reg", "size", "record-size", "console-size", "pmsg-size"):
        value = props.get(name)
        if value is None:
            print(" ", name, "absent")
        elif len(value) % 4:
            print(" ", name, "malformed cell length:", len(value))
        else:
            print(" ", name, "cells:", " ".join(hex(v) for v in cells(value, name)))
    if status not in ("okay", "ok"):
        print("  WARNING: ramoops node is not enabled.")
    if "reg" not in props and "size" in props:
        print("  dynamic reserved-memory request:", " ".join(hex(v) for v in cells(props["size"], "size")))
    elif "reg" not in props:
        print("  WARNING: neither fixed reg nor dynamic size is present.")
    if "no-map" not in props:
        print("  WARNING: ramoops reservation does not declare no-map.")
    print("  Parent bus address/size cells and memory reservation must be verified separately.")
if not found:
    print("WARNING: no ramoops node in compiled DTB; persistent boot logs not established.")
print("Static inventory only; memory reservation and persistence require device validation.")
