# SynThink 5.15 — legacy ION port audit

Date: 2026-12-19
Target: Beryllium / Linux 5.15 / Android vendor compatibility
Primary donor: [SynThinkV1-5.4](https://github.com/synarwars/SynThinkV1-5.4)

## Decision

The legacy ION UAPI headers are staged, but the allocator is **not ported**.
Do not enable `CONFIG_ION` or `CONFIG_QCOM_KGSL` yet. The donor is a Linux
5.4 downstream implementation, while the target is Linux 5.15 and already
contains the upstream DMA-BUF heap framework. A safe port must preserve the
vendor-facing ION ABI while adapting exporter internals to the target kernel.

## Donor inventory

The donor subtree contains 26 source/build files across the ION core and MSM
heap implementation:

- Core: `Kconfig`, `Makefile`, `ion.c`, `ion_buffer.c`,
  `ion_dma_buf.c`, `ion_heap.c`, `ion_private.h`, `ion_trace.h`.
- Heaps: `Kconfig`, `Makefile`, carveout/CMA/system/system-secure heaps,
  MSM system heap, MSM page pool, page pool, secure utilities, MSM platform
  heap registration, and MSM DMA-BUF operations.

The target's `drivers/staging/android/` currently contains Ashmem and
DEBUG_KINFO only. It has no `drivers/staging/android/ion/` subtree, no ION
Kconfig entry, and no ION Makefile wiring. The target does have
`drivers/dma-buf/heaps/` with system and CMA heaps, but those are not a
drop-in replacement for vendor ION heap IDs, private flags, secure heap
semantics or the legacy `/dev/ion` ioctl contract.

## Confirmed Linux 5.4 → 5.15 API blocker

The donor `ion_dma_buf.c` implements the older DMA-BUF exporter callbacks:

```c
void *(*vmap)(struct dma_buf *dmabuf);
void (*vunmap)(struct dma_buf *dmabuf, void *vaddr);
```

The target 5.15 `include/linux/dma-buf.h` expects:

```c
int (*vmap)(struct dma_buf *dmabuf, struct dma_buf_map *map);
void (*vunmap)(struct dma_buf *dmabuf, struct dma_buf_map *map);
```

This is a concrete compile-time incompatibility in the DMA-BUF exporter
operations table. The port must use `struct dma_buf_map` and the 5.15
mapping helpers correctly, including error handling and unmap symmetry. Do
not paper over this with an unsafe function-pointer cast.

## Port sequence and gates

1. **ABI contract:** reconcile generic and MSM ION ioctl structures, heap ID
   bit positions, ABI version, legacy handle semantics, cache operations and
   32-bit compat ioctl layout against the actual Beryllium vendor userspace.
2. **Core exporter:** adapt `ion_dma_buf.c` to 5.15 DMA-BUF map callbacks,
   reservation/fence expectations, mmap, CPU access, cache maintenance and
   attachment map/unmap semantics.
3. **Allocator core:** port buffer lifetime, heap registration, deferred free,
   page pools and error paths against 5.15 memory-management APIs.
4. **MSM heaps:** audit secure heap / SCM interactions, carveout and CMA
   resources, page-pool behavior, DMA attributes and heap IDs against Beryllium
   DT and firmware. Secure heaps must not be enabled without verified SCM and
   memory-region contracts.
5. **Kconfig/build:** wire ION only after all source and symbol dependencies
   are present. Build each required heap configuration and check unresolved
   symbols, modpost and final .config.
6. **Runtime:** verify `/dev/ion`, heap query, allocation/free, DMA-BUF
   attach/map, cache sync, mmap and 32-bit compat behavior on the actual ROM.
   KGSL runtime is a separate gate.

## Current status

| Area | Status |
|---|---|
| Donor source inventory | COMPLETE — 26 files identified |
| UAPI/header intake | STAGED — ABI checker passes in Actions #83–#85 |
| 5.15 DMA-BUF callback adaptation | NOT STARTED — confirmed vmap/vunmap API mismatch |
| ION core and heaps port | NOT STARTED |
| MSM secure heap / SCM / DT audit | NOT STARTED |
| Kconfig and Makefile wiring | NOT STARTED |
| Kernel build with ION enabled | NOT STARTED |
| Vendor ABI and device runtime | NOT TESTED |

## Safety rules

- Keep `CONFIG_ION` and `CONFIG_QCOM_KGSL` disabled until the port is complete.
- Do not treat upstream DMA-BUF heaps as a transparent replacement for legacy
  vendor ION ioctl/heap semantics.
- Do not import the donor subtree wholesale and mark it as Linux 5.15-ready.
- A successful base kernel build or recovery ZIP does not validate ION, KGSL,
  graphics acceleration or physical boot.


## Legacy userspace ABI details found in the donor

The donor `ion.c` does more than expose the generic fd-based UAPI. It also
contains an explicit compatibility path for older handle-based vendor clients
(including the donor's comments naming qdgralloc):

- Legacy allocation/free/map/share/import handle ioctls are translated to
  DMA-BUF file descriptors and an internal handle IDR.
- Legacy cache clean, invalidate and clean+invalidate requests are translated
  to DMA-BUF CPU-access operations.
- Native and 32-bit compat layouts are defined separately for allocation,
  custom ioctl payloads and cache operations. The cache structure field order
  is explicitly documented as matching the Android 4.9 `ion_flush_data`
  layout; matching only ioctl size is not enough.
- The generic `ION_IOC_ABI_VERSION` handler returns
  `ION_CURRENT_ABI_VERSION 2` in this donor, while the Qualcomm header
  separately declares `TARGET_ION_ABI_VERSION 3`. These are distinct
  constants/contracts and must not be conflated. Confirm which version each
  ROM client queries before changing either value.

This makes copying only the public headers insufficient. The port must preserve
both the generic ION fd ABI and the older vendor handle/cache/compat behavior
that the ROM actually uses. The exact 32-bit ioctl numbers and cache semantics
must be validated against the Beryllium userspace binaries or matching source.


## Additional DMA-BUF ops mismatch

A second incompatibility was confirmed by comparing the donor's two exporter
ops tables with the target 5.15 `struct dma_buf_ops`:

- The donor sets legacy `.map` and `.unmap` callbacks in both
  `ion_dma_buf.c` and `msm_ion_dma_buf.c`.
- The target 5.15 `struct dma_buf_ops` has no `.map` or `.unmap`
  members; attachment mapping is expressed through `.map_dma_buf` and
  `.unmap_dma_buf`.
- The donor also uses the old pointer-based `.vmap` / `.vunmap` callbacks,
  while target 5.15 uses `struct dma_buf_map`.

Therefore this is not a one-function signature edit. The port must identify
which legacy ION kernel clients call the old map/unmap path, preserve any
required behavior through supported 5.15 interfaces, and avoid deleting
cache or mapping semantics needed by vendor userspace. The 5.15 API check in
`scripts/verify_ion_abi_stage.py` now pins the target map-based vmap contract;
the complete exporter adaptation remains NOT STARTED.


## ABI provenance lock

The CI checker now verifies Git blob SHA-1 values for all four staged headers
against the reviewed SynThinkV1-5.4 donor:
- generic UAPI `include/uapi/linux/ion.h`
- vendor heap IDs `include/uapi/linux/msm_ion_ids.h`
- Qualcomm UAPI `include/uapi/linux/msm_ion.h`
- kernel API/stub header `include/linux/ion.h`

This catches accidental edits to ioctl structures, heap IDs, flags or kernel
stub declarations even if a superficial regex still passes. A changed blob
must be treated as an intentional ABI review, not silently accepted.


## Implementation acceptance checklist — 2026-12-19

Action #97 completed the base build and packaging checks. This does not build an ION allocator or KGSL driver. Both remain disabled.

Before enabling ION:
- Inventory all donor kernel clients of legacy map/unmap and record their required lifetime and cache semantics.
- Adapt both exporter ops tables to the target DMA-BUF API; review attachment mapping, CPU access, vmap/vunmap and error-path cleanup together.
- Port the core, heap registration, secure/SCM dependencies and native/compat ioctl paths; verify their build dependencies and preserve vendor heap IDs.
- Build with the actual ION implementation enabled in a separate validation configuration before changing the release gate.
- Verify userspace allocation, import, mapping and cache operations on the device. A compile pass alone is insufficient.

No allocator source implementation is claimed by this checklist. KGSL integration remains dependent on the memory path and separate GPU/firmware validation.
