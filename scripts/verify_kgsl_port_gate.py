#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Fail closed if KGSL is enabled before the 5.15 port is complete."""

from pathlib import Path
import re


def fail(message):
    raise SystemExit(f"KGSL port gate: FAIL: {message}")


def main():
    gpu_makefile = Path("drivers/gpu/Makefile").read_text()
    fragment = Path("arch/arm64/configs/beryllium_gki.fragment").read_text()
    plan = Path("docs/KGSL_PORT_PLAN.md").read_text()

    if re.search(r"(?m)^obj-\$\(CONFIG_QCOM_KGSL\)\s*\+=\s*msm/", gpu_makefile):
        fail("KGSL Makefile wiring appeared; update this gate after validating dependencies")
    if re.search(r"(?m)^CONFIG_QCOM_KGSL(?:=|_)\S*", fragment):
        fail("KGSL config was enabled before source/UAPI integration")
    if Path("drivers/gpu/msm/Kconfig").exists() or Path("drivers/gpu/msm/Makefile").exists():
        fail("KGSL source tree appeared; replace the intake guard with real port/build validation")
    # ABI headers may be staged independently; they do not constitute a driver port.
    uapi = Path("include/uapi/linux/msm_kgsl.h")
    kernel_header = Path("include/linux/msm_kgsl.h")
    if uapi.exists():
        uapi_text = uapi.read_text()
        if "#define KGSL_VERSION_MAJOR" not in uapi_text or "#define KGSL_VERSION_MINOR" not in uapi_text:
            fail("staged KGSL UAPI header is incomplete")
    if kernel_header.exists():
        kernel_text = kernel_header.read_text()
        if "kgsl_gpu_num_freqs" not in kernel_text or "kgsl_gpu_stat" not in kernel_text:
            fail("staged KGSL kernel header is incomplete")
    for required in (
        "SynThinkV1-5.4",
        "ABI and memory",
        "Core and MMU",
        "Adreno 630",
        "GMU/HFI",
        "SDM845 DTS/firmware",
        "NOT STARTED",
    ):
        if required not in plan:
            fail(f"KGSL port plan is missing required tracking item: {required}")

    print("KGSL port gate: PASS")
    print("Expected state: KGSL is not integrated or enabled in the Linux 5.15 target.")
    print("Primary donor: SynThinkV1-5.4; this check prevents premature CONFIG_QCOM_KGSL enablement.")


if __name__ == "__main__":
    main()
