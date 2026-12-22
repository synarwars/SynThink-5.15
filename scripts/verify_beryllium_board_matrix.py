#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Guard the Beryllium donor board matrix without claiming donor DTS is ported."""

import json
import re
import sys
from pathlib import Path

MATRIX = Path("arch/arm64/boot/dts/qcom/beryllium-board-matrix.json")
TARGET_DTS = Path("arch/arm64/boot/dts/qcom/sdm845-xiaomi-beryllium.dts")
EXPECTED = {
    "P0 v2": ([60, 0], "sdm845-v2.dtsi"),
    "P0 v2.1": ([60, 0], "sdm845-v2.1.dtsi"),
    "P1 v2.1": ([61, 0], "sdm845-v2.1.dtsi"),
    "P2 v2.1": ([62, 0], "sdm845-v2.1.dtsi"),
    "MP v2.1": ([69, 0], "sdm845-v2.1.dtsi"),
}


def fail(message):
    raise SystemExit(f"Beryllium board matrix: FAIL: {message}")


def main():
    data = json.loads(MATRIX.read_text())
    if data.get("schema_version") != 1:
        fail("unsupported schema version")
    donor = data.get("donor", {})
    if donor.get("repository") != "https://github.com/synarwars/SynThinkV1-5.4":
        fail("KGSL/DT donor priority must remain SynThinkV1-5.4")
    variants = data.get("variants", [])
    if len(variants) != 5:
        fail(f"expected five owner-listed board variants, found {len(variants)}")
    by_name = {item.get("name"): item for item in variants}
    if set(by_name) != set(EXPECTED):
        fail(f"variant names differ: {sorted(by_name)}")
    for name, (board_id, soc_base) in EXPECTED.items():
        item = by_name[name]
        if item.get("board_id") != board_id:
            fail(f"{name}: board-id mismatch")
        if item.get("soc_base") != soc_base:
            fail(f"{name}: SoC base DTSI mismatch")
        for key in ("dts_sha", "board_fragment_sha", "pinctrl_fragment_sha"):
            if not re.fullmatch(r"[0-9a-f]{40}", item.get(key, "")):
                fail(f"{name}: invalid {key}")
        for key in ("dts", "board_fragment", "pinctrl_fragment"):
            if not item.get(key, "").startswith("arch/arm64/boot/dts/xiaomi/beryllium/"):
                fail(f"{name}: unexpected donor path for {key}")

    panels = data.get("panel_references", [])
    expected_panels = {
        "GVO FHD / RM69299 command mode (MP v2.1)":
            "arch/arm64/boot/dts/xiaomi/common/display/dsi-panel-gvo-fhd-rm69299-cmd.dtsi",
        "Tianma FHD / Novatek NT36672A":
            "arch/arm64/boot/dts/xiaomi/beryllium/display/dsi-panel-tianma-fhd-nt36672a-video.dtsi",
        "EBBG FHD / FocalTech FT8719":
            "arch/arm64/boot/dts/xiaomi/beryllium/display/dsi-panel-ebbg-fhd-ft8719-video.dtsi",
    }
    if len(panels) != len(expected_panels):
        fail("panel reference count mismatch")
    if {p.get("name") for p in panels} != set(expected_panels):
        fail("panel reference names mismatch")
    for panel in panels:
        name = panel["name"]
        expected_path = expected_panels[name]
        if panel.get("path") != expected_path:
            fail(f"{name}: unexpected donor panel path")
        if not re.fullmatch(r"[0-9a-f]{40}", panel.get("sha", "")):
            fail(f"{name}: invalid donor panel blob SHA")

    selection = data.get("selection_policy", {})
    if selection.get("status") != "reference-only-not-yet-integrated":
        fail("donor variants must not be represented as integrated target DTBs")
    if not selection.get("p0_v2_and_p0_v2_1_share_board_id"):
        fail("P0 v2/P0 v2.1 duplicate board-id ambiguity must remain explicit")

    target = TARGET_DTS.read_text()
    if 'compatible = "xiaomi,beryllium", "qcom,sdm845";' not in target:
        fail("target root compatible changed; review target DTB selection")
    if not re.search(r"qcom,board-id\s*=\s*<69\s+0>;", target):
        fail("current target is no longer explicitly MP v2.1 board-id 69")
    if 'compatible = "gvo,rm69299-1080p-cmd-display";' not in target:
        fail("current MP v2.1 target must select the GVO RM69299 panel")

    print("Beryllium donor board matrix: PASS (5 reference variants)")
    print("Panel references: GVO RM69299 MP v2.1 target plus Tianma/EBBG donor variants.")
    print("Target integration: MP v2.1 only; P0/P1/P2 variants are NOT ported.")
    print("Guard: P0 v2 and P0 v2.1 both use board-id 60 but different SDM845 base DTSI.")
    print("No multi-board boot support is claimed by this check.")


if __name__ == "__main__":
    main()
