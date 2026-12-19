#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Validate staged legacy Qualcomm ION ABI headers without enabling ION/KGSL."""

from pathlib import Path
import hashlib
import re


def fail(message):
    raise SystemExit(f"ION ABI stage: FAIL: {message}")


def require(path, pattern, description):
    content = Path(path).read_text()
    if not re.search(pattern, content, re.MULTILINE):
        fail(f"{path}: missing {description}")
    return content


def require_git_blob(path, expected_sha):
    content = Path(path).read_bytes()
    header = b"blob " + str(len(content)).encode("ascii") + b"\0"
    actual_sha = hashlib.sha1(header + content).hexdigest()
    if actual_sha != expected_sha:
        fail(f"{path}: ABI header blob SHA mismatch (expected {expected_sha}, got {actual_sha})")


def main():
    # Pin exact ABI header contents to the SynThinkV1-5.4 donor blobs.
    # Update these only after an intentional, reviewed ABI change.
    require_git_blob("include/uapi/linux/ion.h",
                     "371e44662755322ca39e74c47e8882c6099d241f")
    require_git_blob("include/uapi/linux/msm_ion_ids.h",
                     "a2d4e37728807e817348ea5c6deeacc69ade56e7")
    require_git_blob("include/uapi/linux/msm_ion.h",
                     "e68fc55405671e76fd35a28f8ef32ba3f72bea71")
    require_git_blob("include/linux/ion.h",
                     "80c6fdeb48225109dc4fa1a99e9d04309ed32518")

    require("include/uapi/linux/ion.h", r"^#define ION_IOC_ALLOC\b",
            "legacy ION allocation ioctl")
    require("include/uapi/linux/ion.h", r"^#define ION_IOC_HEAP_QUERY\b",
            "ION heap-query ioctl")
    require("include/uapi/linux/msm_ion_ids.h",
            r"^#define ION_QSECOM_TA_HEAP_ID\s+ION_BIT\(19\)",
            "vendor QSECOM heap bit 19")
    require("include/uapi/linux/msm_ion_ids.h",
            r"^#define ION_CAMERA_HEAP_ID\s+ION_BIT\(20\)",
            "vendor camera heap bit 20")
    msm = require("include/uapi/linux/msm_ion.h",
                  r"^#define TARGET_ION_ABI_VERSION\s+3",
                  "vendor ION ABI version 3")
    if "#include <linux/msm_ion_ids.h>" not in msm:
        fail("MSM ION UAPI does not include stable vendor heap-ID definitions")
    kernel = require("include/linux/ion.h", r"struct dma_buf \*ion_alloc\(",
                     "in-kernel ION allocation declaration")
    require("include/linux/ion.h", r"int ion_free\(",
            "in-kernel ION free declaration")
    if "#ifdef CONFIG_ION" not in kernel or "#else" not in kernel:
        fail("kernel ION header must retain CONFIG_ION stubs for safe staging")

    # Pin the Linux 5.15 exporter callback contract that the 5.4 donor must
    # adapt to. Do not silently accept legacy pointer-returning vmap callbacks.
    dmabuf = Path("include/linux/dma-buf.h").read_text()
    if not re.search(
            r"int\s*\(\*vmap\)\(struct dma_buf \*dmabuf,\s*"
            r"struct dma_buf_map \*map\)", dmabuf):
        fail("target DMA-BUF API is not the expected 5.15 dma_buf_map vmap contract")
    if not re.search(
            r"void\s*\(\*vunmap\)\(struct dma_buf \*dmabuf,\s*"
            r"struct dma_buf_map \*map\)", dmabuf):
        fail("target DMA-BUF API is not the expected 5.15 dma_buf_map vunmap contract")
    if not re.search(r"struct sg_table \*\s*\(\*map_dma_buf\)", dmabuf):
        fail("target DMA-BUF API is missing attachment map_dma_buf callback")
    if not re.search(r"void\s*\(\*unmap_dma_buf\)", dmabuf):
        fail("target DMA-BUF API is missing attachment unmap_dma_buf callback")

    config = Path("arch/arm64/configs/beryllium_gki.fragment").read_text()
    if re.search(r"(?m)^CONFIG_ION=(?:y|m)\s*$", config):
        fail("CONFIG_ION must remain disabled until the allocator port is complete")
    if re.search(r"(?m)^CONFIG_QCOM_KGSL(?:=|_)", config):
        fail("CONFIG_QCOM_KGSL must remain disabled until KGSL is complete")

    require("drivers/staging/android/ion/Makefile",
            r"obj-\$\(CONFIG_ION\)", "conditional ION core wiring")
    for name in ("ion.c", "ion_buffer.c", "ion_dma_buf.c", "ion_heap.c"):
        if not Path("drivers/staging/android/ion", name).is_file():
            fail(f"missing staged ION source: {name}")
    require("drivers/staging/android/Kconfig",
            r'source "drivers/staging/android/ion/Kconfig"', "ION Kconfig wiring")
    require("drivers/staging/android/Makefile",
            r"ion/", "ION directory wiring")

    print("ION ABI stage: PASS")
    print("Staged: generic ION UAPI, MSM heap IDs, MSM ION UAPI, kernel API header.")
    print("Pinned: all four ION headers match reviewed SynThinkV1-5.4 Git blobs.")
    print("ION sources are staged and wired, not yet validated as a working allocator.")
    print("Pending: heap registration, KGSL integration, build and runtime validation.")
    print("CONFIG_ION and CONFIG_QCOM_KGSL remain disabled; no driver support is claimed.")
    print("Target DMA-BUF vmap/vunmap and attachment map/unmap contract: Linux 5.15.")


if __name__ == "__main__":
    main()
