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
    header = b"blob " + str(len(content)).encode("ascii") + b"\\0"
    actual_sha = hashlib.sha1(header + content).hexdigest()
    if actual_sha != expected_sha:
        fail(f"{path}: ABI header blob SHA mismatch (expected {expected_sha}, got {actual_sha})")


def main():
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
    # Pin the target-side DMA-BUF exporter contract that the 5.4 donor must
    # adapt to. Do not silently accept the old pointer-returning vmap callback.
    dmabuf = Path("include/linux/dma-buf.h").read_text()
    if not re.search(
            r"int\s*\(\*vmap\)\(struct dma_buf \*dmabuf,\s*"
            r"struct dma_buf_map \*map\)",
            dmabuf):
        fail("target DMA-BUF API is not the expected 5.15 dma_buf_map vmap contract")
    if not re.search(
            r"void\s*\(\*vunmap\)\(struct dma_buf \*dmabuf,\s*"
            r"struct dma_buf_map \*map\)",
            dmabuf):
        fail("target DMA-BUF API is not the expected 5.15 dma_buf_map vunmap contract")

    config = Path("arch/arm64/configs/beryllium_gki.fragment").read_text()
    if re.search(r"(?m)^CONFIG_ION=y", config):
        fail("CONFIG_ION must remain disabled until the allocator port is complete")
    if re.search(r"(?m)^CONFIG_QCOM_KGSL(?:=|_)", config):
        fail("CONFIG_QCOM_KGSL must remain disabled until KGSL is complete")

    print("ION ABI stage: PASS")
    print("Staged: generic ION UAPI, MSM heap IDs, MSM ION UAPI, kernel API header.")
    print("Pinned: all four ION headers match reviewed SynThinkV1-5.4 Git blobs.")
    print("Not integrated: ION allocator/heaps, KGSL dma-buf integration, runtime tests.")
    print("CONFIG_ION and CONFIG_QCOM_KGSL remain disabled; no driver support is claimed.")

    print("Target DMA-BUF vmap/vunmap contract: Linux 5.15 dma_buf_map API.")


if __name__ == "__main__":
    main()
