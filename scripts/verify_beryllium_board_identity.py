#!/usr/bin/env python3
"""Check that the packaged board identity matches the reference matrix."""
import json
from pathlib import Path
import sys

# Reuse the same FDT parser as the NVT validation (no external dtc needed).
from verify_beryllium_nvt_dtb import parse_dtb, cells

matrix = json.loads(Path("arch/arm64/boot/dts/qcom/beryllium-board-matrix.json").read_text())
root = parse_dtb(Path(sys.argv[1]).read_bytes())["/"]
board = cells(root.get("qcom,board-id", b""), "qcom,board-id")
msm = cells(root.get("qcom,msm-id", b""), "qcom,msm-id")
matches = [v["name"] for v in matrix["variants"] if v["board_id"] == board]
if board != [69, 0] or msm != [321, 0x20001] or matches != ["MP v2.1"]:
    raise SystemExit(f"Unexpected packaged board identity: {board}, {msm}, {matches}")
print("Packaged board identity: MP v2.1; other variants remain unverified.")
