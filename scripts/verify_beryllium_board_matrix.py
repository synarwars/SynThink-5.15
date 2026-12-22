#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Verify the five Beryllium board/MSM identities and their payload order."""
import json
from pathlib import Path

ROOT = Path("arch/arm64/boot/dts/qcom")
EXPECTED = [
    ("P0 v2", [60, 0], [321, 0x20000], "sdm845-xiaomi-beryllium-p0-v2.dts"),
    ("P0 v2.1", [60, 0], [321, 0x20001], "sdm845-xiaomi-beryllium-p0-v2.1.dts"),
    ("P1 v2.1", [61, 0], [321, 0x20001], "sdm845-xiaomi-beryllium-p1-v2.1.dts"),
    ("P2 v2.1", [62, 0], [321, 0x20001], "sdm845-xiaomi-beryllium-p2-v2.1.dts"),
    ("MP v2.1", [69, 0], [321, 0x20001], "sdm845-xiaomi-beryllium.dts"),
]

def fail(message):
    raise SystemExit(f"Beryllium board matrix: FAIL: {message}")

data = json.loads((ROOT / "beryllium-board-matrix.json").read_text())
if data.get("schema_version") != 1:
    fail("unsupported schema version")
if data.get("donor", {}).get("repository") != "https://github.com/synarwars/SynThinkV1-5.4":
    fail("donor reference changed")
variants = {v.get("name"): v for v in data.get("variants", [])}
if len(variants) != 5:
    fail("expected exactly five variants")
for name, board, msm, dts_name in EXPECTED:
    item = variants.get(name)
    if not item or item.get("board_id") != board or item.get("msm_id") != msm:
        fail(f"{name}: board/MSM identity mismatch")
    if item.get("target_dts") != str(ROOT / dts_name):
        fail(f"{name}: target DTS mismatch")
    if not (ROOT / dts_name).is_file():
        fail(f"{name}: target DTS missing")
    if item.get("integration_status") != "registered-and-included-in-five-dtb-payload; common-hardware-baseline":
        fail(f"{name}: integration status mismatch")
policy = data.get("selection_policy", {})
if policy.get("payload_order") != [x[0] for x in EXPECTED]:
    fail("payload order mismatch")
if policy.get("status") != "five-dtb-build-and-payload-integrated-hardware-variant-deltas-pending":
    fail("hardware delta limitation must remain explicit")
makefile = (ROOT / "Makefile").read_text()
for _, _, _, dts_name in EXPECTED[:4]:
    if "+= " + dts_name.removesuffix(".dts") + ".dtb" not in makefile:
        fail(f"{dts_name} is not registered in Makefile")
if "sdm845-xiaomi-beryllium.dtb" not in makefile:
    fail("MP v2.1 DTB is not registered")
print("Beryllium board matrix: PASS (5 DTBs registered in payload order)")
print("Note: all five share the 5.15 MP v2.1 hardware baseline; downstream hardware deltas remain pending.")
