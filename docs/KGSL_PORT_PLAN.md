# SynThink 5.15 — KGSL / Adreno 630 port plan

## Current state

KGSL donor source is staged under drivers/gpu/msm/ and conditionally wired
into Kconfig and Makefile. It is not yet a working Linux 5.15 driver.
ION donor source is staged only under `reference/beryllium-5.4/ion-source/`; it is not active target code and no dma-buf callback adaptation has been integrated yet.
Both CONFIG_ION and CONFIG_QCOM_KGSL remain disabled pending compilation,
dependency closure, device tree, firmware and runtime validation.
See [PORTING_STATUS.md](PORTING_STATUS.md) for the overall ledger.

## Source priority and provenance

Primary source: [SynThinkV1-5.4](https://github.com/synarwars/SynThinkV1-5.4), owner-designated known-good Beryllium 5.4 tree. The following immutable blob IDs were read from that repository's `main` branch during this intake:

| Component | Donor path | Blob SHA |
|---|---|---|
| KGSL Kconfig | `drivers/gpu/msm/Kconfig` | `c8a42ede323a171842b6d55eb5169a377ebe8410` |
| KGSL Makefile | `drivers/gpu/msm/Makefile` | `d989de99a6fb307e69128e040e0bf552117d8c86` |
| KGSL core | `drivers/gpu/msm/kgsl.c` | `99c3207530c5ceae249e8ce069f70e914ad4723e` |
| KGSL MMU | `drivers/gpu/msm/kgsl_mmu.c` | `33fcaabf838dd9e887bf662f47c50035796c5ffc` |
| Adreno common | `drivers/gpu/msm/adreno.c` | `fcff7a072eb7641982192242bd651773d30aa909` |
| Adreno A6xx | `drivers/gpu/msm/adreno_a6xx.c` | `9d1c1ed2ec52575a89b0fbdbafd053b0f346da66` |
| A6xx GMU | `drivers/gpu/msm/adreno_a6xx_gmu.c` | `e3e86852e3e1f8b7b6f3875e6874cdd3ebfd8b8e` |
| A6xx HFI | `drivers/gpu/msm/adreno_a6xx_hfi.c` | `b7bb64f5f831aa5ada6077a20f85d9f35acb3aaa` |
| Adreno TZ governor | `drivers/gpu/msm/governor_msm_adreno_tz.c` | `7d75b95bf9928359a970b9c0e3564e7aea273c57` |
| GPU bandwidth governor | `drivers/gpu/msm/governor_gpubw_mon.c` | `af437abf107e6b96fd088ebdaf5fc847cb5190db` |
| KGSL kernel header | `include/linux/msm_kgsl.h` | `e5950b135dda79ba87f1abb3c95e05c971ebc0b0` |
| KGSL UAPI | `include/uapi/linux/msm_kgsl.h` | `88de6b324991558a2044b71e50d35d0246c6b17b` |
| SDM845 KGSL GPU DTS | `arch/arm64/boot/dts/qcom/sdm845-gpu.dtsi` | `b36e79e7da95a39be18eb2c7ae72e97b67cb0a13` |
| SynThinkV1 Beryllium defconfig | `arch/arm64/configs/vendor/synthink_defconfig` | `b24a9c269e77cc5095214bc811b38f6a8abee42f` |

Secondary comparison source: [SynThink-5.4](https://github.com/synarwars/SynThink-5.4). The 5.10 repository and `rebaseexp` remain valuable for ROM/4.9 behavior and provenance comparisons, but do not supersede SynThinkV1-5.4 as the KGSL donor.

## Port dependency order

1. **ABI and memory:** UAPI ioctl definitions, kernel KGSL header, ION compatibility, dma-buf import/export, shared memory, mmap/cache attributes, sync fences and compat ioctl paths.
2. **Core and MMU:** KGSL device lifecycle, memory pools, pagetable, IOMMU/SMMU contexts, fault handling and Qualcomm subsystem restart.
3. **Adreno 630:** A6xx register definitions, ringbuffer/command submission, legacy SQE behavior, snapshot and fault recovery.
4. **GMU/HFI:** firmware loading, GMU memory regions, mailbox/interrupts, power domains, clocks, regulators and interconnect votes.
5. **Power/performance:** devfreq integration, Adreno TZ and GPU bandwidth governors, GPUCC/GCC clock topology, OPP/frequency tables and thermal limits.
6. **DTS and firmware:** reconcile the donor's downstream `sdm845-gpu.dtsi` with the 5.15 target's SDM845 GPU/GPUCC nodes and the ROM firmware inventory. Do not copy the donor DTS wholesale.
7. **Build and runtime:** wire Kconfig/Makefiles only after dependencies are present; compile built-in first; validate symbol/config closure; then test GPU probe, firmware, `/dev/kgsl-3d0`, EGL/Vulkan rendering, suspend/resume and recovery.

## Explicit non-goals for this intake stage

- Do not copy the complete 5.4 KGSL subtree into 5.15 and call it ported.
- Do not enable KGSL config while its sources and UAPI are missing.
- Do not remove DRM/MSM merely because KGSL is being added; reconcile shared GPU resources first.
- Do not change ThinLTO, BakaSU, or the deferred LZ4 decision as part of KGSL intake.
- Do not treat successful kernel compilation as proof of GPU runtime compatibility.

## Completion gates

| Gate | Required evidence | Status |
|---|---|---|
| Donor provenance | Source paths and blob IDs recorded | COMPLETE |
| ABI header intake | Donor UAPI and kernel header imported with provenance | STAGED — not a functional driver |
| Target gap inventory | Original gap inventoried; source now staged and wired | COMPLETE — inventory only |
| ABI and dependency port | 5.15-compatible code integrated | NOT STARTED |
| Kconfig/Makefile integration | Conditional wiring added; build with dependencies unresolved | PARTIAL — wiring only |
| SDM845 DTS/firmware integration | GPU/GMU resources and firmware validated | NOT STARTED |
| CI build | KGSL-enabled kernel and DTBs compile | NOT STARTED |
| Device runtime | KGSL probe, `/dev/kgsl-3d0`, graphics and power tests | NOT STARTED |

This document tracks source intake and gates only. It does not claim that KGSL has been ported.


## 2026-12-19 — legacy ION ABI intake

The first memory-compatibility intake is staged from the owner's primary donor,
**SynThinkV1-5.4**:

| Target path | Donor blob |
|---|---|
| `include/uapi/linux/ion.h` | `371e44662755322ca39e74c47e8882c6099d241f` |
| `include/uapi/linux/msm_ion_ids.h` | `a2d4e37728807e817348ea5c6deeacc69ade56e7` |
| `include/uapi/linux/msm_ion.h` | `e68fc55405671e76fd35a28f8ef32ba3f72bea71` |
| `include/linux/ion.h` | `80c6fdeb48225109dc4fa1a99e9d04309ed32518` |

CI checks the vendor heap-ID positions and ABI version 3 through
`scripts/verify_ion_abi_stage.py`.

**This is ABI/header intake only, not an ION implementation.** The target still
does not contain the donor ION allocator, heap implementations or 5.15
compatibility work. KGSL dma-buf import/export, cache maintenance, mmap,
synchronization fences and compat ioctl paths remain unimplemented.
`CONFIG_ION` and `CONFIG_QCOM_KGSL` must remain disabled until those
dependencies are ported and linked successfully.


## 2026-12-19 — ION source compatibility audit

The complete SynThinkV1-5.4 ION donor subtree was inventoried (26 files).
The target 5.15 tree has no ION subtree or staging Kconfig/Makefile wiring;
it does have upstream DMA-BUF heaps, which do not automatically preserve
legacy vendor ION ioctl, heap-ID, private-flag or secure-heap semantics.

A concrete blocker was confirmed in `dma_buf_ops`: the donor exporter uses
the old pointer-returning `vmap(dmabuf)` / pointer-based `vunmap(dmabuf,
vaddr)` callbacks, while the target 5.15 API requires
`int vmap(dmabuf, struct dma_buf_map *)` and map-based `vunmap`.
The exporter and all dependent heap operations must be adapted, not cast.

See [ION_PORT_AUDIT.md](ION_PORT_AUDIT.md) for inventory, API mismatch,
port order and completion gates. Until the ION core, MSM heaps, secure/SCM
dependencies and runtime ABI are validated, keep `CONFIG_ION` and
`CONFIG_QCOM_KGSL` disabled.

## 2026-12-19 — intake progress correction

The historical audit below the intake sections describes the pre-import tree.
The current tree contains the staged ION and KGSL sources, with conditional
KGSL build wiring. Neither driver is enabled or validated on hardware.
The CI gate was updated to accept staged sources while rejecting premature
enablement. See PORTING_STATUS.md for remaining work and CI evidence.
