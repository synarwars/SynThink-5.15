#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Validate one compiled Beryllium DTB against the board/MSM selection matrix."""
import sys
from pathlib import Path
from verify_beryllium_nvt_dtb import parse_dtb, cells

EXPECTED = {
    ((60, 0), (321, 0x20000)): "P0 v2",
    ((60, 0), (321, 0x20001)): "P0 v2.1",
    ((61, 0), (321, 0x20001)): "P1 v2.1",
    ((62, 0), (321, 0x20001)): "P2 v2.1",
    ((69, 0), (321, 0x20001)): "MP v2.1",
}
if len(sys.argv) != 2:
    raise SystemExit("usage: verify_beryllium_board_identity.py DTB")
root = parse_dtb(Path(sys.argv[1]).read_bytes())["/"]
board = tuple(cells(root.get("qcom,board-id", b""), "qcom,board-id"))
msm = tuple(cells(root.get("qcom,msm-id", b""), "qcom,msm-id"))
name = EXPECTED.get((board, msm))
if name is None:
    raise SystemExit(f"Unexpected Beryllium identity: board={board}, msm={msm}")
print(f"Compiled board identity: {name} board={board} msm={msm}")
