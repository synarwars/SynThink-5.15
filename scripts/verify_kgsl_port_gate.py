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

    wiring = r"(?m)^obj-\$\(CONFIG_QCOM_KGSL\)\s*\+=\s*msm/"
    if not re.search(wiring, gpu_makefile):
        fail("missing conditional KGSL directory wiring")
    if re.search(r"(?m)^CONFIG_QCOM_KGSL(?:=|_)\S*", fragment):
        fail("KGSL config was enabled before source port validation")
    if re.search(r"(?m)^CONFIG_ION=(?:y|m)\s*$", fragment):
        fail("ION config was enabled before allocator validation")
    kconfig = Path("drivers/Kconfig").read_text()
    if 'source "drivers/gpu/msm/Kconfig"' not in kconfig:
        fail("missing KGSL Kconfig source")
    for path in ("drivers/gpu/msm/Kconfig", "drivers/gpu/msm/Makefile",
                 "drivers/gpu/msm/kgsl.c", "drivers/gpu/msm/adreno_a6xx.c",
                 "drivers/gpu/msm/adreno_a6xx_gmu.c"):
        if not Path(path).is_file():
            fail(f"missing staged source: {path}")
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
    print("Expected state: KGSL source and conditional wiring staged; driver remains disabled.")
    print("Primary donor: SynThinkV1-5.4; this check prevents premature CONFIG_QCOM_KGSL enablement.")


if __name__ == "__main__":
    main()
