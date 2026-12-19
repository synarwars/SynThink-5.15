#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Report whether the built DTB exposes a ramoops console; never invent RAM."""
import argparse
from pathlib import Path
from verify_beryllium_nvt_dtb import parse_dtb, strings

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
    for name in ("status", "reg", "record-size", "console-size", "pmsg-size"):
        value = props.get(name)
        print(" ", name, value.hex() if value is not None else "absent")
if not found:
    print("WARNING: no ramoops node in compiled DTB; persistent boot logs not established.")
print("Static inventory only; memory reservation and persistence require device validation.")
