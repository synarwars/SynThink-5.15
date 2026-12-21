#!/usr/bin/env python3
"""Stage five compiled Beryllium DTBs into an existing AnyKernel3 template.
Usage: python3 scripts/stage_beryllium_dtb.py manifest.json template output
Manifest: JSON object with keys p0-v2, p0-v2.1, p1-v2.1, p2-v2.1, mp-v2.1
and values paths to compiled DTBs. Output is a new directory, not a flash test.
Requires dtc (for inspecting board-id); no boot image is modified.
"""
import json
import pathlib
import shutil
import struct
import subprocess
import sys

IDS = {"p0-v2": 60, "p0-v2.1": 60, "p1-v2.1": 61,
       "p2-v2.1": 62, "mp-v2.1": 69}

def main():
    manifest, template, output = map(pathlib.Path, sys.argv[1:4])
    entries = json.loads(manifest.read_text())
    if set(entries) != set(IDS):
        raise SystemExit("Manifest must contain exactly the five named variants")
    if output.exists():
        raise SystemExit("Output already exists; refusing to overwrite")
    if not (template / "anykernel.sh").is_file():
        raise SystemExit("Missing AnyKernel3 template anykernel.sh")
    blobs = []
    for name, board in IDS.items():
        path = pathlib.Path(entries[name])
        data = path.read_bytes()
        if len(data) < 40 or struct.unpack(">I", data[:4])[0] != 0xd00dfeed:
            raise SystemExit(f"{name}: not a flattened device tree")
        size = struct.unpack(">I", data[4:8])[0]
        if size > len(data) or size < 40:
            raise SystemExit(f"{name}: invalid DTB size")
        actual = subprocess.check_output(
            ["fdtget", "-t", "u", str(path), "/", "qcom,board-id"],
            text=True).split()
        if not actual or int(actual[0]) != board:
            raise SystemExit(f"{name}: unexpected board-id {actual}")
        blobs.append(data[:size])
    shutil.copytree(template, output)
    (output / "dtb").write_bytes(b"".join(blobs))
    print("Staged dtb in", output, "(verify boot image layout before flashing)")

if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    main()
