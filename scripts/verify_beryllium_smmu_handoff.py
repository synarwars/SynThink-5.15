#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Fail-closed source audit for Beryllium's bootloader splash/SMMU handoff."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DTS = (ROOT / "arch/arm64/boot/dts/qcom/sdm845-xiaomi-beryllium.dts").read_text()
QCOM = (ROOT / "drivers/iommu/arm/arm-smmu/arm-smmu-qcom.c").read_text()
CORE = (ROOT / "drivers/iommu/arm/arm-smmu/arm-smmu.c").read_text()


def require(condition, message):
    if not condition:
        raise SystemExit("Beryllium SMMU handoff audit: FAIL: " + message)


# Keep the SMMU enabled for its many IOMMU-backed clients. Never solve a
# splash symptom by disabling the whole Apps SMMU.
require(re.search(r"&apps_smmu\s*\{[^}]*status\s*=\s*\"okay\";", DTS, re.S),
        "Apps SMMU must remain enabled")
require(re.search(r"framebuffer@9d400000\s*\{[^}]*reg\s*=\s*<0\s+0x9d400000\s+0\s+0x2400000>;", DTS, re.S),
        "bootloader splash framebuffer range changed")
require(re.search(r"framebuffer@9d400000\s*\{[^}]*no-map;", DTS, re.S),
        "splash framebuffer must remain no-map")
require(re.search(
    r"ramdump_fb_region@af000000\s*\{(?=[^}]*reg\s*=\s*<0\s+0xaf000000\s+0\s+0x1000000>)"
    r"(?=[^}]*no-map;)[^}]*\}", DTS, re.S),
    "known-good ramdump framebuffer reservation changed")
require(re.search(
    r"ramoops@b0000000\s*\{(?=[^}]*reg\s*=\s*<0\s+0xb0000000\s+0\s+0x400000>)"
    r"(?=[^}]*record-size\s*=\s*<0x40000>)"
    r"(?=[^}]*console-size\s*=\s*<0x40000>)"
    r"(?=[^}]*ftrace-size\s*=\s*<0x40000>)"
    r"(?=[^}]*pmsg-size\s*=\s*<0x200000>)[^}]*\}", DTS, re.S),
    "known-good ramoops reservation or buffer sizes changed")
# The three reference ranges must remain disjoint and correctly adjacent.
splash = (0x9d400000, 0x2400000)
ramdump = (0xaf000000, 0x1000000)
ramoops = (0xb0000000, 0x400000)
require(splash[0] + splash[1] <= ramdump[0],
        "splash and ramdump framebuffer reservations overlap")
require(ramdump[0] + ramdump[1] == ramoops[0],
        "ramdump framebuffer and ramoops reservations must remain adjacent")

# Qualcomm cfg_probe must snapshot bootloader-programmed valid stream matches
# before the core reset, so the driver's software S2CR state can restore the
# display stream's bypass mapping after reset.
m = re.search(r"static int qcom_smmu_cfg_probe\([^)]*\)\s*\{(.*?)\n\}", QCOM, re.S)
require(m is not None, "qcom_smmu_cfg_probe() missing")
body = m.group(1)
for token, description in [
    ("ARM_SMMU_GR0_SMR(i)", "read bootloader SMR entries"),
    ("ARM_SMMU_SMR_VALID", "filter valid bootloader stream entries"),
    ("smmu->smrs[i].id", "preserve stream ID"),
    ("smmu->smrs[i].mask", "preserve stream mask"),
    ("smmu->smrs[i].valid = true", "mark preserved stream valid"),
    ("smmu->s2crs[i].type = S2CR_TYPE_BYPASS", "preserve bypass behavior"),
]:
    require(token in body, "cfg_probe does not " + description)

probe_call = CORE.find("err = arm_smmu_device_cfg_probe(smmu);")
reset_call = CORE.find("arm_smmu_device_reset(smmu);", probe_call)
require(probe_call >= 0 and reset_call > probe_call,
        "expected SMMU config snapshot before hardware reset")

print("Beryllium SMMU handoff source audit: PASS")
print("Apps SMMU remains enabled; splash framebuffer reservation is retained.")
print("Qualcomm bootloader stream mappings are captured before reset.")
print("Static source check only: it does not prove runtime splash preservation or boot success.")
