# SynThink 5.15 — Porting status

Last consolidated from existing evidence: 2026-12-22
Target: POCO F1 / Beryllium / SDM845, Linux 5.15, existing Android ROM/vendor environment based on Linux 4.9.

This is the single status ledger for the 5.15 port. Update the relevant row when a change is made; do not repeat completed ROM extraction or inventory work unless new source changes invalidate it.

## Evidence baseline already available in SynThink-5.10

- `source-romarrow13.zip` and its SHA-256 are recorded in `SOURCE_MANIFEST.md`.
- ROM boot image is Android boot image v1, 4096-byte page size, gzip kernel, 1.36 MB ramdisk, appended Qualcomm DTB tail; the embedded ROM kernel is Linux 4.9.337.
- ROM fstab, first-stage EXT4 system/system_ext/vendor mounts, userdata EXT4/F2FS + ICE encryption, UFS boot path and AVB0 vbmeta were extracted.
- All 17 appended DTBs were inventoried; five Beryllium board variants were identified: P0 v2, P0 v2.1, P1 v2.1, P2 v2.1 and MP v2.1.
- Panel variants, Novatek and FocalTech DT nodes, GPIO 31/32, Adreno 630 firmware names, zram/LMKD/cgroup expectations were documented.
- `rebaseexp` is the owner's known-booting Linux 4.9 ROM behavior reference; `hydra5.4` is an additional Linux 5.4 implementation reference. Neither is a drop-in kernel image for 5.15.

## Work ledger

| Area | Status | Evidence / next action |
|---|---|---|
| ROM boot image and ramdisk baseline | DONE — reference extracted | Keep the ROM ramdisk/fstab/AVB facts as compatibility requirements. Do not replace the ROM boot image wholesale. |
| Boot-chain integration into 5.15 | IN PROGRESS | Verify boot image header/page size, kernel placement, appended DTB handoff, cmdline, init/fstab expectations and AVB/recovery behavior as one chain. No claim of 4.9 vendor ABI compatibility. |
| Beryllium board DTBs | SOURCE MATRIX RECORDED; TARGET STILL MP-ONLY | `arch/arm64/boot/dts/qcom/beryllium-board-matrix.json` records all five donor variants and source blob IDs from SynThinkV1-5.4. `scripts/verify_beryllium_board_matrix.py` is wired into CI. P0 v2 and P0 v2.1 both declare board-id 60 but use different SDM845 base DTSI revisions; do not select by board-id alone. Target 5.15 still builds only MP v2.1. Actual DTS port and bootloader selection remain pending. |
| Tianma NT36672A + Novatek NT36672A | SOURCE + DT + CI STATIC CHECKS; DEVICE UNVERIFIED | Current main DTS selects Tianma FHD video mode with NVT touch wiring; VDDIO uses PM8998 L14 and panel bias uses LAB/IBB. The EBBG FT8719 panel remains a separate experimental overlay. GVO RM69299 is not the current default. Firmware and real panel/touch runtime remain unverified. |
| EBBG + FocalTech | EXPERIMENTAL PANEL DRIVER + DTS OVERLAY; NOT HARDWARE-VALIDATED | FT8719 panel driver and FocalTech touch driver source are present. The EBBG overlay now overrides the base GVO VCI rail with LAB/IBB bias supplies and removes GVO TE wiring. This is source/DT integration only; actual EBBG panel + FocalTech touch hardware pairing and bootloader selection remain unverified. |
| Adreno 630 KGSL | KGSL SOURCE STAGED; DRIVER NOT PORTED | `include/uapi/linux/msm_kgsl.h` and `include/linux/msm_kgsl.h` imported from SynThinkV1-5.4 with exact donor blob IDs. The donor KGSL subtree is now staged under `drivers/gpu/msm/` with conditional Kconfig/Makefile wiring, but it is not a completed Linux 5.15 port: `CONFIG_QCOM_KGSL` remains disabled. ION implementation is only staged under `reference/beryllium-5.4/ion-source/`; active ION allocator integration, DMA-BUF API adaptation, memory manager, MMU/SMMU, A6xx/GMU dependency closure, firmware and DT integration remain pending. |
| Firmware inventory | PARTIAL | ROM audit found Adreno 630 firmware names. Verify exact paths and hashes against the 5.15 driver requests. Novatek firmware references still need a confirmed source/path. |
| UFS, ICE, encryption and mounts | PARTIAL | ROM contract extracted. Confirm resolved 5.15 config and actual drivers/DT support; 4.9 modules must not be assumed loadable. |
| Thermal, CPU frequency and power | NOT VERIFIED | Audit resolved config, TSENS/PMIC sensors, OPP/CPR/DCVS, cooling and charger paths against ROM behavior. |
| Vendor 4.9 module ABI | NOT COMPATIBLE BY ASSUMPTION | Build required drivers into 5.15 or port compatible implementations. Do not ship 4.9 .ko modules into 5.15. |
| BakaSU Manual Hook | BUILD CONFIG VERIFIED | Pinned integration and Kconfig checks pass in CI; runtime root grant still untested. |
| Recovery ZIP / Image.gz-dtb | BUILD VERIFIED | CI #61 passed including package and payload checks. Physical recovery flash and boot remain untested. |
| Early-boot pstore / reserved memory | STATIC DTB + CI PASS; DEVICE UNVERIFIED | Build #203 passed the exact ArrowOS MP v2.1 16 MiB `0xaf000000` ramdump framebuffer reservation, 4 MiB `0xb0000000` ramoops window, buffer-size checks, and coverage of all 19 reserved intervals with no overlap. The generated DTB report confirms the ramoops node is enabled. Actual pstore persistence still requires a failed-boot test on device. |
| Physical boot to Android | NOT TESTED / NOT PASSED | Requires a controlled device boot. A green CI run is not a boot test. |

## Commit plan

1. **ROM / boot chain:** consolidate boot image, ramdisk, fstab, cmdline, DTB selection and AVB/recovery compatibility. Add automated static checks only for facts that can be proven from repository inputs.
2. **Hardware / drivers:** port the five board DTB variants and reconcile display/touch, KGSL/Adreno 630, firmware, UFS/ICE and thermal dependencies. Do not enable a driver through config alone.
3. **Build / recovery:** build all required objects, validate the exact Image.gz-dtb payload and boot-only Hydra ZIP, and publish a concise artifact manifest. Physical boot remains a separate device gate.

## Rules for status claims

- `BUILD PASS` means CI completed the stated build/package checks only.
- `STATIC DTB PASS` means source/compiled-tree checks only.
- `BOOT PASS` requires the actual POCO F1 to boot the target ROM to Android userspace.
- `HARDWARE PASS` requires the relevant panel/touch/GPU/storage/etc. runtime test.
- Never promote a status based only on a successful compile or ZIP creation.


## Source provenance clarification (owner-confirmed)

Use this source hierarchy for the remaining 5.15 work. This corrects the earlier overly broad wording that described KGSL as coming primarily from a generic 5.10 donor lineage.

| Reference repository / material | Correct role in this project | Current use / limitation |
|---|---|---|
| [SynThinkV1-5.4](https://github.com/synarwars/SynThinkV1-5.4) | **Primary KGSL / Adreno 630 implementation reference** | The repository contains `drivers/gpu/msm/` (including A6xx-related sources), and its Beryllium vendor defconfig is available. This is the first source to inspect for KGSL porting. Linux 5.4 code still needs a careful 5.15 API/dependency port; do not copy the subtree blindly. |
| [SynThink-5.4](https://github.com/synarwars/SynThink-5.4) | Secondary 5.4 source/reference | Use for cross-checking implementation and components where relevant. It is not the primary KGSL source when SynThinkV1-5.4 has the required KGSL implementation. |
| [SynThink-5.10](https://github.com/synarwars/SynThink-5.10) | Consolidated source intake, manifests and ROM/compatibility research | It contains material assembled from multiple source lineages. Treat its manifest and archive inventory as provenance records, not proof that every included component originated in a 5.10 kernel. |
| `rebaseexp` (stored in SynThink-5.10) | Known-booting Linux 4.9 ROM/kernel behavior reference, per owner | Use for 4.9 vendor ABI, boot and device behavior comparisons. Some source content is derived from the owner's 5.4 source repositories; trace individual files before assigning origin. It is not a 5.15 drop-in. |
| `hydra5.4` (stored in SynThink-5.10) | Additional Linux 5.4 implementation reference | Compare selectively with SynThinkV1-5.4 and SynThink-5.4. Do not overlay archives wholesale. |

### Updated KGSL port sequence

1. Inventory the complete KGSL subtree and related headers/UAPI, Kconfig/Makefile entries, Adreno 6xx/GMU, devfreq governors, memory allocators and SDM845 DTS resources from **SynThinkV1-5.4 first**.
2. Compare relevant differences against SynThink-5.4 and the 5.10/rebaseexp material. Record per-component origin and any divergence before selecting code.
3. Port the selected implementation to Linux 5.15 in dependency order. Preserve Beryllium/Adreno 630 behavior, but adapt interfaces rather than importing a 5.4 tree wholesale.
4. Build and validate KGSL with the 5.15 target config and DT. Only then change KGSL status from NOT PORTED to PORTED / BUILD VERIFIED. Runtime `/dev/kgsl-3d0`, GPU firmware, rendering and suspend/resume remain separate device tests.

**Important:** identifying a donor source is not the same as integrating it. KGSL remains NOT PORTED in SynThink-5.15 until its source, dependencies, config and DT are actually integrated and built.


## Latest implementation cycle (2026-12-19)

The following changes are now in the repository branch `recovery/hydra-dump-write`:

| Commit | Change | CI / validation meaning |
|---|---|---|
| `85205730b12ae5660157e454406b8023adcd9ac0` | Added the five-board donor matrix JSON with exact SynThinkV1-5.4 source paths/blob IDs. | Metadata only; no new DTBs. |
| `e30ede217e0ae2561f6c017c26c7d8969c0e0033` | Added board-matrix consistency checker. | Checks reference metadata and explicitly guards the P0 v2/P0 v2.1 duplicate board-id ambiguity. |
| `7a3e026d26e541dcc2696cfc18957a9f041a7eb8` | Added board-matrix check to the kernel build workflow. | CI now runs the check before kernel configuration/build. |
| `44091e88adc61d04a01754e34a59cc65c861939e` | Changed build concurrency to queue commits instead of cancelling the previous run. | Each pushed commit can receive its own Actions run. |
| `73f75184bfa2b4469192472cdb4edf09492fe631` | Added KGSL donor/dependency plan and exact source blob inventory. | Intake evidence only; no KGSL source port. |
| `4a1e4adaf9b803c96b5e5e9ba5ccd72121385131` | Added fail-closed KGSL port gate script. | Ensures KGSL remains disabled until the source/UAPI/Makefile port exists. |
| `70f2f059955af45675204395bd0023b2c2939302` | Added KGSL gate to the build workflow. | CI checks KGSL status before building. |

**Important CI note:** runs #66 and #67 were cancelled by the original `cancel-in-progress: true` setting. Setting only `cancel-in-progress: false` still leaves GitHub's default single-pending-run replacement behavior, so commit `ceb8576` changes the workflow to `queue: max` (up to 100 pending runs, FIFO). Do not count cancelled runs as build passes.

### Next actual source integration tasks

1. Port the Beryllium DTS board variants into the 5.15 binding/model. Resolve P0 v2 versus P0 v2.1 selection using the ROM DTB table and SoC revision information before enabling additional DTBs.
2. Start KGSL ABI and memory dependencies from SynThinkV1-5.4, then adapt to Linux 5.15. Do not enable `CONFIG_QCOM_KGSL` until the full dependency chain is present.
3. Port KGSL memory and MMU implementation against Linux 5.15 APIs, then reconcile SDM845 GPUCC/GCC clocks, SMMU, GMU resources and firmware before enabling the driver.
4. Keep panel/touch, UFS/ICE and thermal work tracked as separate gates; don't label the whole device stack complete after a kernel compile.

The CI run result for each commit must be recorded separately. A queued or in-progress run is not a pass, and no physical boot or hardware runtime pass is claimed here.


## Latest repository-wide update — 2026-12-19

- **KGSL/ION ABI intake:** staged four legacy ION headers from SynThinkV1-5.4.
  CI checks vendor heap-ID positions and ION ABI version 3.
- **Not complete:** ION allocator/heaps, KGSL dma-buf integration, cache/mmap
  semantics, sync fences, KGSL core/MMU, Adreno A630, GMU/HFI, clocks/OPP,
  firmware/DTS and physical-device runtime validation.
- **Build checkpoint:** Action #73 completed successfully, including kernel
  compile, output validation, BakaSU Manager retrieval and single recovery ZIP
  packaging. The new ION ABI check is part of the next workflow and is not
  yet claimed as passed.
- **Safety:** `CONFIG_ION` and `CONFIG_QCOM_KGSL` remain disabled. Header
  staging is not proof of allocator or GPU driver support.
- **Source ownership:** SynThinkV1-5.4 is the primary KGSL/ION donor;
  SynThink-5.10 remains the ROM/Linux 4.9 behavior and boot-contract reference.


## Latest implementation and CI ledger — 2026-12-19

### ION port audit
- Added `docs/ION_PORT_AUDIT.md` after inspecting the complete
  SynThinkV1-5.4 ION donor tree and the target Linux 5.15 DMA-BUF interfaces.
- Donor inventory: 26 files across ION core and MSM heaps; target has no
  ION subtree or Kconfig/Makefile wiring.
- Confirmed a concrete 5.4 → 5.15 exporter API mismatch:
  donor uses pointer-returning `dma_buf_ops.vmap`; target requires
  `int vmap(struct dma_buf *, struct dma_buf_map *)` and matching map-based
  `vunmap`. This must be adapted before the donor exporter can compile.
- ION allocator, MSM heaps, secure/SCM path and runtime ABI remain NOT PORTED.
  `CONFIG_ION` and `CONFIG_QCOM_KGSL` remain disabled.

### Verified Actions results
| Run | Commit | Result | Meaning |
|---|---|---|---|
| #79 | `18379cf4` | SUCCESS | Base ION ABI-stage workflow; predates the later corrected checker step. |
| #80 | `53d22236` | FAILURE | Initial ION ABI checker pattern failure. |
| #81 | `35c0155e` | FAILURE | Same checker failure carried forward. |
| #82 | `d63e7d7d` | FAILURE | Same checker failure carried forward. |
| #83 | `c76b18ef` | SUCCESS | Corrected checker; ION ABI stage passed. |
| #84 | `356e945a` | SUCCESS | Full build workflow completed successfully. |
| #85 | `df208d1a` | SUCCESS | Full build workflow completed successfully, including configure, kernel build, output validation, BakaSU Manager retrieval and recovery ZIP packaging. |

Run #85 uploaded artifact `SynThink-5.15-Beryllium-release` (83,402,209
bytes; not expired at verification). This is a **BUILD/PACKAGE PASS only**.
It is not a physical-device boot or hardware-runtime pass.

The earlier runs #74–#78 remain cancelled; they are not converted into
successful runs by #79–#85. The later runs validate the subsequent commits.

### Remaining priority
1. Port the legacy ION DMA-BUF exporter API and core safely, using
   `docs/ION_PORT_AUDIT.md` as the gate.
2. Complete ION heap/SCM/DT dependencies before wiring or enabling it.
3. Continue KGSL core/MMU and Adreno 630 only after the memory ABI path is
   ready; keep the KGSL gate fail-closed.
4. Separately finish five-board DTB support, display/touch variants,
   UFS/ICE, thermal/power and physical boot validation.


- Additional donor ABI review: SynThinkV1-5.4 implements both generic fd-based
  ION ioctls and legacy handle-based allocation/free/map/share/import plus
  cache clean/invalidate operations. Native and 32-bit compat payload layouts
  differ. The donor reports generic `ION_CURRENT_ABI_VERSION=2` while the
  MSM header separately defines `TARGET_ION_ABI_VERSION=3`; these must not
  be treated as the same version. See `docs/ION_PORT_AUDIT.md`.


### Repository update trail after the #85 build
- `7d2f6892`: added the detailed ION port audit.
- `53f9f000`: recorded the verified #79–#85 Actions outcomes and ION API blocker in this ledger.
- `afbae2a8`: linked the ION compatibility blocker from the KGSL port plan.
- `6e11eaeb`: added a CI assertion for the Linux 5.15 DMA-BUF map-based vmap/vunmap API (this intermediate checker revision is superseded by the corrected revision below).
- `8d9f4178`: corrected the callback-signature regular expressions in the ION checker.
- `43a3c959` and `5d8b811a`: linked the ION audit from the project README.
- `2eced752`: documented legacy handle-based ION ioctls, cache operations and 32-bit compat layouts.
- `97b46416`: added those ABI requirements to this repository-wide ledger.

At the time of this ledger update, Action #86 (intermediate checker commit
`6e11eaeb`) was still in progress and Action #87 (corrected checker commit
`8d9f4178`) was pending in the FIFO queue. Neither is counted as a pass yet.
Re-check the Actions page before treating either result as final.


- Further ION audit: the donor's DMA-BUF ops tables also assign legacy
  `.map` / `.unmap` callbacks, which do not exist in the target 5.15
  `struct dma_buf_ops`; target attachment mapping uses
  `.map_dma_buf` / `.unmap_dma_buf`. The port must reconcile old kernel
  client mapping semantics, not merely change vmap signatures.


### ION checker follow-up
- Action #86 (`6e11eaeb`) has now completed **FAILURE** at
  `Verify staged legacy ION ABI headers`: the newly added callback regex was
  over-escaped and did not match the valid target 5.15 header. All earlier
  donor-matrix and KGSL-gate checks in that run passed; kernel configure/build
  steps were skipped because the ION gate failed.
- Corrected regexes were committed as `8d9f4178`. Action #87 for that commit
  is now **IN PROGRESS**, not yet a pass.
- The detailed ION audit also records a second source incompatibility:
  donor legacy `.map/.unmap` ops are absent from the target 5.15
  `dma_buf_ops`; the target uses attachment `.map_dma_buf/.unmap_dma_buf`.


### ION ABI provenance guard
- Strengthened `scripts/verify_ion_abi_stage.py` to pin all four staged
  ION headers to their reviewed SynThinkV1-5.4 Git blob hashes and check the
  target 5.15 DMA-BUF attachment map/unmap callbacks.
- This is an ABI regression guard only; it does not implement the allocator
  or certify userspace/runtime compatibility.


### Latest CI and ABI checker correction — 2026-12-19
- Action #87 (`8d9f4178`) passed the ION DMA-BUF API gate and is still
  compiling the kernel at the time of this note. Do not count the full build
  as passed until the run finishes.
- An intermediate checker revision (`58fd9281`, Action #88 pending) added
  the Git-blob helper but did not yet invoke it from `main()`. That revision
  is superseded and is not considered the completed provenance guard.
- Commit `5a7ecb19` activates the four exact donor-blob SHA checks and adds
  explicit checks for the target 5.15 DMA-BUF attachment map/unmap callbacks.
  Action #89 is pending for this revision.
- Latest observed branch HEAD before this ledger update: the active branch
  includes the corrected checker and its corresponding documentation. Runs
  #87, #88 and #89 have not all completed; only their individual finished
  steps may be reported as passed.

### Status update — 2026-12-19
- Action #87, attempt 2, commit 8d9f4178: SUCCESS. All steps including LZ4/EROFS guards, kernel build, output validation, BakaSU Manager retrieval and recovery ZIP upload passed. This is not a physical boot pass.
- The exact ION provenance checker at 5a7ecb19 is not validated by #87. #88 and #89 were cancelled; rerun validation is still required.
- ION allocator and KGSL remain unported; physical boot, display, touch and GPU runtime validation remain outstanding.

### Follow-up — 2026-12-19
- Commit 6fe25ffc strengthens the staged ION config guard: reject both built-in and modular ION while the allocator is incomplete. This is a CI guard change, not an ION implementation.
- #87 attempt 2 passed the full build and packaging on 8d9f4178. #89 was cancelled before jobs started; the exact donor-blob checks and the new guard still need a completed CI run.
- ION exporter/core, heaps, KGSL, additional board DTBs and physical boot validation remain outstanding. LZ4 and EROFS were not changed by this update.


### Verified checkpoint: Action #97 (2026-12-19)
- [Run #97](https://github.com/synarwars/SynThink-5.15/actions/runs/50440485237) completed successfully. The build job passed the donor board matrix, KGSL gate, staged ION ABI header checks, kernel configuration, LZ4/EROFS guards, kernel compilation, output verification, BakaSU Manager retrieval, recovery ZIP packaging and artifact upload.
- This is a build/package pass, not a physical boot or hardware pass. ION and KGSL remain disabled; the guard passing does not implement either driver.
- Next: adapt the ION exporter and allocator against the 5.15 DMA-BUF API, including legacy compat and cache semantics, before enabling ION. Then integrate KGSL from SynThinkV1-5.4 and complete the board/display/storage work. Keep the existing LZ4 configuration unchanged.


### Build #97 artifact checkpoint
- Source commit: `6fe25ffc503b8b86a02567046540070f5ab6addd` (not subsequent documentation commits).
- [Action #97](https://github.com/synarwars/SynThink-5.15/actions/runs/50440485237): build and package job SUCCESS.
- Artifact: `SynThink-5.15-Beryllium-release`, ID 17290628646, 83,397,776 bytes; GitHub archive SHA-256 `09e11477c1b1e0062a7da5991253af46069ac944de3713b6f15b2ccc881bf104`. GitHub reported expiry 2027-01-18 04:18:27 UTC; availability is time-limited. This is the artifact archive digest, not the kernel or inner ZIP digest.
- Verified: build, static gates and recovery packaging. Not verified: physical boot, GPU, panel/touch, vendor compatibility or root runtime.
- Still pending: ION implementation and compat/cache validation; KGSL/Adreno port; remaining board DTBs; display/touch, storage and power validation. LZ4 configuration unchanged.
- Later documentation-only commits do not constitute a new kernel build.

### Compiled DTB identity gate
- Commit c6523e39 extends scripts/verify_recovery_package.py to inspect the compiled FDT root and require Beryllium compatible, board-id <69 0> and msm-id <321 0x20001> in the packaged MP v2.1 DTB. This checks the actual binary, not just DTS text.
- This is a new validation change, not a completed multi-board port. Its CI result is pending; #97 predates this change. No physical boot or hardware validation is implied.
- ION allocator, KGSL, additional board DTBs and runtime validation remain outstanding. LZ4/EROFS configuration unchanged.

### Action #98 checkpoint — 2026-12-19
- [Action #98](https://github.com/synarwars/SynThink-5.15/actions/runs/50444341508), source c6523e393f08cc035b956516f21e38c4efff9b01: SUCCESS. The build job completed all steps, including the compiled DTB identity gate, kernel build, output verification, BakaSU Manager retrieval, recovery ZIP packaging and artifact upload.
- This is a build/package pass for the MP v2.1 DTB only, not a physical boot or hardware pass. No claim of support for the other four board variants.
- Remaining implementation: ION exporter/core and heaps, KGSL/Adreno 630, other board DTBs, display/touch, storage/encryption and power validation. LZ4/EROFS unchanged.
- The current branch head includes documentation commits after the tested source; #98 does not validate later source changes.

### FDT parser follow-up
- Commit 7e5d49dd8069dad709af84ee4485f05c3464c339 rejects missing or multiple FDT root nodes in the recovery package validator. This is a validation-only change, not a board port.
- Its CI result is pending; #98 predates this change. No physical boot test has been performed.
- Remaining work is unchanged: ION and KGSL source integration, four additional board variants, display/touch, storage/encryption and power validation.

### Latest checkpoint — Action #99 and panel inventory
- [Action #99](https://github.com/synarwars/SynThink-5.15/actions/runs/50446736222) completed SUCCESS for source 7e5d49dd8069dad709af84ee4485f05c3464c339. All build, DTB identity, packaging and upload steps passed. This is not a device boot test.
- Commit 9ca2fa913207ef8edb09351ce6d8437910dd856a adds panel-reference inventory validation for the Tianma/Novatek and EBBG/FocalTech donor paths and SHA format. It does not port either panel or validate actual donor blob content. CI for this change is pending.
- Remaining: ION allocator/exporter and KGSL implementation; four non-MP board variants; complete panel/touch, storage/encryption and power integration; physical boot and hardware tests. No change to LZ4/EROFS.

### Panel donor source staging — 2026-12-19
- 4a19cf56 and 587b32ef: copied the Tianma NT36672A and EBBG FT8719
  panel DTSI files from SynThinkV1-5.4 main into
  reference/beryllium-5.4/display/. Both destination Git blob hashes were
  re-read and match the donor inventory (b3c90e6b and 2b39daaa).
- These are reference files, not included in the target DTB or compiled.
  Their downstream MDSS properties require translation to the target DRM
  panel driver; no panel runtime support or boot success is claimed.
- Next: compare panel timings, command sequences, power and reset requirements
  against the target driver before implementing EBBG support. ION/KGSL,
  remaining board variants and physical boot validation remain pending.
- No LZ4/EROFS changes. CI for the new commits has not been verified.

### First physical boot priority
- Goal: reach Android home screen on the existing 4.9 vendor ROM, not merely
  produce a ZIP. No physical boot or home-screen pass has been established.
- Before recommending a flash: verify the actual board/panel variant, boot
  image format and vendor compatibility; preserve a known-working boot image
  and a recovery route. The current packaged DTB is MP v2.1 only.
- Display/touch, vendor graphics (ION/KGSL), storage and early init remain
  blockers to a credible home-screen test. The two staged panel references
  are not integrated. Do not equate successful CI with device readiness.
- After a compatible candidate is built, test boot, display, touch, storage,
  graphics and reboot separately; record the exact artifact/commit and result.

### Display source review — 2026-12-19
- Commit 72d327d3 adds docs/display/NT36672A_REVIEW.md: inspected target DRM panel driver, its command format, supplies, reset and error path. This is source review only; no driver or DTB change.
- Next compare donor command packets, timings and wiring with target; review regulator error-path balancing. EBBG requires separate integration.
- Overall: build/package checkpoint #99 passed; physical boot and home screen remain unverified. ION/KGSL, remaining board DTBs, display/touch, storage and power remain incomplete. LZ4/EROFS unchanged.

### NT36672A prepare cleanup — 2026-12-19
- Source commit fad85a3dba4d59fdb43e19618da398ff1f0f6531 changes the existing NT36672A driver: return immediately if bulk power-on fails; after a later DSI prepare failure, call the existing power-off helper to balance enabled supplies.
- This is an untested source change, not a panel port or proof of display output. CI and physical testing are pending. Previous successful #99 predates this change.
- Remaining: compare donor panel timings and commands, EBBG support, touch, ION/KGSL, four additional board variants, storage and power; boot to homescreen remains unverified. LZ4/EROFS unchanged.

### Batch integration checkpoint — 2026-12-19
- Requested next batch: ION + KGSL together, then the four remaining DTB variants together. Keep separate validation for each subsystem and board.
- Current review: NT36672A target uses two-byte command entries, one parameter per DCS write, and fixed panel descriptor modes. Do not assume arbitrary donor command packets can be copied into this format. The prepare failure cleanup is present in the source; it has not been verified on hardware.
- Completed before this checkpoint: MP v2.1 compiled-DTB identity gate and build/package checkpoint #99; donor panel references staged. These are not evidence of physical boot.
- Still pending: ION allocator/exporter and legacy compatibility, KGSL/Adreno integration, four additional board DTBs, panel/touch integration, storage and power validation, and a physical boot to home screen. No new implementation or CI pass is claimed by this note.
- Preserve LZ4/EROFS. Validate the actual board and retain a known-good boot image before any device test.

### ION + KGSL donor inventory — 2026-12-19
- Inspected SynThinkV1-5.4 main donor: drivers/staging/android/ion contains Kconfig, Makefile, heaps, ion.c, ion_buffer.c, ion_dma_buf.c, ion_heap.c, ion_private.h, ion_trace.h.
- Donor drivers/gpu/msm contains 105 top-level entries, including KGSL and Adreno sources. Donor UAPI headers include ion.h, msm_ion.h, msm_ion_ids.h and msm_kgsl.h under include/uapi/linux.
- Target drivers/gpu/msm is absent. Target has the upstream DMA-BUF subsystem; donor ION and KGSL are not yet integrated. A direct copy is not a validated 5.15 port.
- Pending: allocator/exporter and heap integration, legacy ABI and cache behavior, KGSL/Adreno dependencies and device tree, build and runtime validation. Keep gates disabled until implemented and tested. No new kernel build or hardware test was performed in this inventory step.

### Additional external donor candidates
- Qualcomm 5.15 tree: https://github.com/Mint-Kernel/kernel-msm (kernel.lnx.5.15.r1-rel); candidate for KGSL API comparison, not verified for beryllium.
- Android 5.15 tree: https://github.com/danascape/kernel-msm-5.15 (android14-5.15); candidate only, not a 4.9 vendor compatibility guarantee.
- Beryllium 4.19 project: https://github.com/Beryllium-4-19-Project/devicetree_qcom-sdm845/blob/master/sdm845-ion.dtsi describes legacy ION heap bindings; compare reserved-memory and heap IDs against the actual target before use.
- Google Qualcomm graphics module: https://android.googlesource.com/kernel/msm-modules/graphics/ (android-msm-sw5100-5.15-android15-qpr2) is a newer platform reference, not a drop-in SDM845 driver.
- These are source leads only; no code imported or runtime compatibility established in this step. Existing ION/KGSL, board, display and boot blockers remain.

### ION source staging — 2026-12-19
- Commits 7ce9143c, 05c96a3c and this commit stage the ION core, heap sources and four legacy UAPI headers from SynThinkV1-5.4 tree e55932f48699ce2d5a264a1084482bc0841d58eb under reference/beryllium-5.4/ion-source/. Original paths and license headers retained.
- Reference only: not compiled, not yet ported to 5.15. KGSL, heap IDs, reserved memory and vendor ABI integration remain pending. No new build or device boot test was performed. Do not flash based on this staging.

### ION build-tree integration — 2026-12-19
- Copied the staged ION tree to drivers/staging/android/ion and wired its Kconfig and Makefile into Android staging. This is an initial import, NOT a completed 5.15 port. CONFIG_ION remains disabled by default; no defconfig change.
- Existing include/linux/ion.h and UAPI headers must be checked against this implementation. API compatibility, heap registration, KGSL, build and runtime validation remain pending. Do not flash as a working ION/KGSL build.

### ION initial integration — 2026-12-19
- 6a035dff: imported ION into drivers/staging/android/ion and wired Android Kconfig/Makefile; CONFIG_ION remains off by default.
- 37f5b7e7 and b015c4e7: adapted core and MSM ION dma-buf vmap/vunmap callbacks to the target dma_buf_map API and removed obsolete map/unmap callbacks. Source-level changes only; not compiled or runtime tested.
- af6b6bf2: staged six KGSL/Adreno donor files as references, not a complete driver. Remaining KGSL files, dependencies, DT and integration are pending.
- ION heap registration, remaining API compatibility, vendor ABI, reserved memory and build validation are not complete. No bootable candidate or physical boot test established. Do not enable or flash as a finished port.

### KGSL donor import and overall status — 2026-12-19
- All 105 donor files from SynThinkV1-5.4 drivers/gpu/msm are now in the corresponding target directory (batches 1–8). This is an unported import, not a working 5.15 driver.
- ION core and MSM dma-buf vmap/vunmap adaptation started; remaining heap registration, API and vendor ABI compatibility pending. ION remains disabled by default.
- KGSL Kconfig/Makefile integration, dependencies, 5.15 API adaptation, GPU DT bindings, firmware and vendor compatibility remain pending.
- No build or hardware test performed for these imports. Display/touch, storage/power and remaining DTB variants also remain open. Goal: boot beryllium with 4.9 vendor to homescreen. Do not flash as a completed port.

### KGSL build wiring — 2026-12-19
- Added drivers/gpu/msm/Kconfig to drivers/Kconfig and conditional msm/ directory wiring to drivers/gpu/Makefile. This is build-tree wiring only; CONFIG_QCOM_KGSL remains disabled.
- Next: resolve Kconfig symbols and dependencies, adapt 5.4 driver APIs to 5.15, compile with ION and KGSL enabled in a separate validation configuration, then validate DT/firmware and runtime. No new CI or device boot pass claimed.

### KGSL CI gate alignment — 2026-12-19
- Updated scripts/verify_kgsl_port_gate.py to match the staged source and conditional build wiring. The previous gate rejected the newly imported directory unconditionally, so it would fail before compilation.
- Gate now checks required source files, Kconfig/Makefile wiring and that ION/KGSL remain disabled in the target fragment. This is a static check, not a compile test.
- Remaining: compile and port ION/KGSL in a separate validation configuration, resolve dependencies and DT/firmware, then test hardware. No new CI result or boot pass claimed.

### Documentation reconciliation — 2026-12-19
- Updated KGSL_PORT_PLAN.md current-state and gate table to distinguish completed source intake and conditional wiring from an unbuilt, unvalidated driver port. Historical audit sections remain as provenance.
- CI run for 8547f476 was not yet visible when checked; no build pass claimed.


### ION Kconfig wiring correction — 2026-12-19
- Source audit found that the ION Makefile directory was wired but its Kconfig was not sourced from Android staging. Added the missing source inside the ANDROID condition.
- Extended the ION ABI stage gate to check core source presence and Kconfig/Makefile wiring; corrected its stale status text. This is a static integration correction, not a successful ION build.
- CONFIG_ION and KGSL remain disabled in the target fragment. Heap registration, API adaptation, vendor ABI, GPU DT/firmware, display/touch, storage/power and remaining board variants still require work. No hardware boot or new CI pass is claimed.

### Checkpoint after ION wiring — 2026-12-19
- [Action 50474094240](https://github.com/synarwars/SynThink-5.15/actions/runs/50474094240) completed SUCCESS for commit 82f33dc9caf5213633248b7a128b48b53ab37bd5. This validates the existing default configuration and packaging, not an enabled ION/KGSL build or a device boot.
- Added compiled NVT DTB parser checks for header/block bounds, alignment, overlapping structure/string blocks and duplicate properties. These are static validation checks only; the next CI run must verify them against the actual built DTB.
- Current source intake: ION and KGSL are staged and conditionally wired; both remain disabled. ION heap registration and API/ABI adaptation, KGSL compilation and dependencies, GPU firmware/DT, EBBG/FocalTech, four additional board variants, storage/power and physical boot remain open.
- NVT/Tianma MP v2.1 remains the only current target DTB. No physical display, touch, GPU or home-screen pass is established. LZ4/EROFS unchanged.

### DTB provider validation — 2026-12-19
- Extended the compiled MP v2.1 NVT/Tianma validator to resolve phandles, check regulator and GPIO providers, and reject explicitly disabled nodes or ancestors. Static checks only; CI and hardware validation pending.
- ION/KGSL remain disabled and unported; additional board DTBs, EBBG/FocalTech, storage/power and boot-to-home remain open. LZ4/EROFS unchanged.

### NVT panel probe cleanup — 2026-12-19
- Added match-data validation and DRM panel unregister on DSI attach failure. CI and hardware validation pending.
- ION/KGSL remain disabled and incomplete; additional boards, EBBG/FocalTech, storage/power and physical home-screen boot remain unverified. LZ4/EROFS unchanged.

### Provider checker correction
- PMI8998 LAB/IBB nodes lack regulator-name in the donor DTSI; recognize their parent compatible instead. Static check only; CI pending. ION/KGSL and remaining board, storage and boot work remain open.

### CI #117–#119 failure follow-up — 2026-12-19
- #116 passed for 29399078 only. #117, #118 and #119 failed at Build kernel during the DTB validation step; #119 log reports `vddio-supply: unrecognized regulator provider`. Kernel compilation reaching this step is not a successful package.
- The source DTS defines vddio via RPMh ldo14, whose child lacks regulator-name. Updated the validator to recognize RPMh children only under the matching PM8998 regulator controller; LAB/IBB recognition retained. This is a checker correction, not a hardware fix. New CI result pending.
- ION/KGSL remain unported and disabled; MP v2.1 only; other boards, display/touch runtime, storage/power and home-screen boot remain unverified. No new flash-ready claim. LZ4/EROFS unchanged.

- Follow-up: corrected an over-escaped RPMh child-name regex in the NVT DTB checker. CI pending; the earlier intermediate checker must not be counted as passing.

### Build #121 verification — 2026-12-19
- Commit ce2b08f7: [CI #121](https://github.com/synarwars/SynThink-5.15/actions/runs/50485906407) completed successfully. Artifact SynThink-5.15-Beryllium-release is present and not expired (85,774,473 bytes at inspection).
- CI completed kernel build, output checks, NVT DTB validation, recovery ZIP packaging and artifact upload. This establishes build/package success only, not hardware boot or ROM compatibility. Artifact contents have not been independently extracted or flashed in this check.
- Next: validate the MP v2.1 NVT panel and touch on actual hardware, collect boot evidence, and complete the remaining ION/KGSL port, other board variants, storage and power validation. No claim of homescreen boot or universal support.
- #120 failed; #121 supersedes it for the current commit. LZ4/EROFS checks passed in CI; runtime behavior remains unverified.

### Recovery payload integrity guard — 2026-12-19
- Added gzip stream verification through EOF (CRC/length), nonempty decompressed kernel check, and duplicate/unsafe ZIP member path rejection to scripts/verify_recovery_package.py.
- This strengthens package validation only. CI for this change is pending; #121 predates it. No hardware boot, NVT display, touch or home-screen pass is claimed.
- Remaining: ION/KGSL implementation and validation, other board variants, display/touch, storage/power and physical boot. LZ4/EROFS unchanged.

### Early boot storage priority — 2026-12-19
- Action #122 completed SUCCESS for d285e006 (package integrity guard). This is not a physical boot test.
- Enabled CONFIG_SCSI_UFS_QCOM and CONFIG_PHY_QCOM_QMP in the Beryllium fragment: the target DT uses qcom,ufshc and qcom,sdm845-qmp-ufs-phy, and the matching drivers exist in this tree. The prior generic GKI fragment did not explicitly enable the Qualcomm host.
- CI now checks built-in UFS host/PHY, SCSI disk, inline crypto, device mapper, EXT4/F2FS and filesystem encryption in the resolved config. New build result pending; this is not proof of UFS/ICE operation or vendor compatibility.
- Still pending: verify actual UFS/ICE hardware and ROM mount, NVT display/touch, ION/KGSL and GPU, remaining board DTBs, power and physical boot to home. LZ4/EROFS unchanged. Do not flash as a verified bootable build.

### Boot diagnostics checkpoint — 2026-12-19
- Action #123 (a73be6f4) completed SUCCESS: build/package only, including early UFS/crypto config checks. No physical boot result.
- Added a compiled-DTB ramoops inventory report to the build artifact. It reports presence and properties only; absence is a warning, not proof of persistent logging. No RAM address is invented or reserved by this change.
- Next boot-critical work: verify ROM-compatible memory reservations and pstore/ramoops layout against the known-booting 4.9 reference before enabling persistent logging; continue NVT, UFS/ICE and ION/KGSL integration. GPU and physical home-screen boot remain unverified. Other boards and EBBG/FocalTech remain pending. LZ4/EROFS unchanged.

### UFS boot DT validation — 2026-12-19
- #124 for cef5627a was in progress at inspection; no pass claimed.
- Added compiled-DTB checks for enabled Qualcomm UFS host and PHY, PHY linkage, ICE register name, regulator providers and first clock/reset/IOMMU providers. CI exports the static report.
- This does not validate every provider specifier, actual UFS/ICE operation, ROM mounts or hardware boot. New CI result pending.
- Remaining: ROM-compatible memory reservation and pstore evidence, NVT runtime, ION/KGSL port, additional boards, EBBG/FocalTech, power and boot to home. LZ4/EROFS unchanged.

### Early initramfs boot priority — 2026-12-20
- Action #125 (269dc3ae) completed SUCCESS for the default build and package, including UFS DT checks; no physical boot evidence.
- Explicitly request external initramfs and gzip ramdisk support in the Beryllium fragment. CI now checks the resolved initrd, gzip and extended (not forced) command-line configuration. This protects the ROM boot-image ramdisk handoff; the actual ramdisk compression and boot behavior still require verification. New CI result pending.
- NVT/Tianma MP v2.1 remains the only target. UFS/ICE runtime, panel/touch, ION/KGSL, vendor compatibility and boot to homescreen remain unverified. Other boards and EBBG/FocalTech remain pending. LZ4/EROFS and BakaSU manual hook unchanged.

### Android early device nodes — 2026-12-20
- Action #126 (dc386013) was in progress at inspection; no pass claimed.
- Explicitly enable devtmpfs, leaving automatic kernel mounting off so Android init controls /dev. CI checks resolved devtmpfs, binder IPC, binderfs and tmpfs alongside the initramfs and storage gates. This is configuration preparation, not proof of init execution or a boot fix.
- Still open: physical NVT/Tianma boot, vendor 4.9 compatibility, ION/KGSL API port and GPU, storage/ICE runtime, remaining boards and EBBG/FocalTech. No change to LZ4/EROFS or BakaSU manual hook. New CI pending.

### Boot checkpoint — 2026-12-20
- Actions #126 (dc386013) and #127 (e47e89ff) completed successfully for their respective commits. These are build/package results only, not physical boot results.
- Added an ARM64 Image header check to the recovery payload validator, in addition to gzip CRC and exact kernel+DTB checks. This new check requires CI validation.
- Priority remains boot to Android on the 4.9 vendor ROM, NVT/Tianma first. ION/KGSL are imported but not yet ported or enabled; storage/ICE, panel/touch and actual boot remain unverified. Other boards and EBBG/FocalTech remain pending. LZ4/EROFS and BakaSU manual hook unchanged.

### Boot diagnostics checkpoint — 2026-12-20
- Action #128 completed SUCCESS for 9f77bdcd (ARM64 Image header and recovery package checks). This is a build/package pass, not a physical boot test.
- Enabled timestamped kernel printk and added resolved-config CI checks for early boot diagnostics. This does not enable persistent RAM logging or change the bootloader command line; new CI pending.
- Done: MP v2.1 NVT/Tianma static DT checks, UFS and initramfs config checks, recovery ZIP integrity checks. Partial: display/touch and vendor compatibility. Pending: ION/KGSL port and runtime, other board DTBs, storage/ICE runtime, power and physical boot to home. No device boot result established.

### Boot diagnostics inventory — 2026-12-20
- #129 was in progress at inspection for ee8a6dff; no pass claimed.
- Expanded ramoops inventory to show node status, decoded cells and missing-reg warnings. This is diagnostic only; no reserved memory or boot behavior changed. New CI pending.
- Priority: NVT/Tianma MP v2.1 early boot, UFS/ICE and vendor compatibility; physical boot and ION/KGSL remain unverified. No flash-ready claim.


### CI #130 verification — 2026-12-20
- [Action #130](https://github.com/synarwars/SynThink-5.15/actions/runs/50571814234) completed SUCCESS for f99263e5a9bced7783f376bb309085b733cbd7c8. Build job completed; SynThink-5.15-Beryllium-release artifact was present and not expired at inspection.
- This is build/package success only. The ramoops inventory is diagnostic, not a persistent logging implementation or boot fix.
- Priority remains NVT/Tianma MP v2.1 early boot on the existing 4.9 vendor ROM. Physical boot, display/touch, UFS/ICE and thermal/power remain unverified; ION/KGSL are not yet a validated working stack. Other board variants remain pending.
- Before recommending a device test, review boot-chain compatibility and retain a known-working recovery path. No physical boot pass is claimed.


### Recovery FDT layout guard — 2026-12-20
- Commit 2e0402c1 adds alignment, bounds, non-overlap and reserve-map termination checks to the packaged DTB validator in scripts/verify_recovery_package.py. CI validation pending; no kernel driver or boot behavior changed.
- #130 succeeded for f99263e5 only; this new guard is not covered by that result.
- Boot priority: NVT/Tianma MP v2.1, existing 4.9 vendor ROM. Build/package checks are complete for #130; physical boot, UFS/ICE mounts, display/touch, thermal/power and ION/KGSL vendor compatibility remain unverified or incomplete. Other board variants remain pending. LZ4/EROFS and BakaSU manual hook unchanged.
- No flash-ready or homescreen boot claim. Next: verify CI for this change and reconcile the ROM boot-chain contract before device testing.

### Boot priority checkpoint — CI #131
- [Run #131](https://github.com/synarwars/SynThink-5.15/actions/runs/50576184726) completed successfully for 2e0402c11c9474e0437e7dc35759644aa2a84296. This validates the build workflow with the new FDT layout guard, not a physical boot.
- Prioritize a real 5.15 early-boot trace from the NVT/Tianma MP v2.1 device and compare the boot image/ramdisk and vendor contract against the known-booting 5.4 reference. The existing 4.9 dmesg is not a failing 5.15 trace.
- ION/KGSL are imported but not yet ported and enabled; UFS/ICE, display/touch and power remain runtime-unverified. No boot-to-home pass established. Preserve LZ4/EROFS and BakaSU manual hook.

### Boot-first follow-up — 2026-12-20
- Added scripts/collect-recovery-boot-evidence.sh: read-only recovery-side collector for available pstore, last_kmsg and recovery mount table. No mounting or flashing. Recovery uname is not the failed kernel. Logs may contain private data; review before sharing.
- Diagnostic tooling only, not a boot fix. No device test performed. #131 passed for 2e0402c1; collector change not yet CI verified.
- DONE: build/package guards, MP v2.1 static checks, storage/initramfs config checks. PARTIAL: NVT/Tianma, UFS/ICE and vendor compatibility. NOT DONE: enabled and validated ION/KGSL, full display/touch and storage runtime, physical boot to home. Preserve LZ4/EROFS and BakaSU manual hook.

### Boot-first evidence follow-up — 2026-12-20
- Commit 2c2124d6 extends the read-only recovery collector with available
  boot-reason and slot properties and a missing-pstore-directory notice.
  Recovery properties may describe recovery rather than the failed boot;
  no partition writes or mounts are performed. Review logs for private data
  before sharing. This is diagnostic tooling, not a boot fix.
- DONE: previous build/package and static MP v2.1 checks (#131 for 2e0402c1).
- PARTIAL: NVT/Tianma, UFS/ICE, ROM/vendor boot contract; physical operation
  remains unverified. Collector changes are not covered by #131.
- NOT DONE: physical boot to home, validated ION/KGSL, remaining board variants,
  full display/touch and storage/power runtime validation. No new boot test
  or CI pass claimed. LZ4/EROFS and BakaSU manual hook unchanged.
- Next boot-first action: obtain the failing 5.15 boot trace if available and
  compare against the known-booting 4.9 ROM boot contract before choosing a fix.

### Boot image contract inspector — 2026-12-20
- Added scripts/inspect_android_boot_v01.py for read-only inspection of Android
  boot image v0/v1 header, aligned component offsets, bounds and SHA-256.
  Run on a local copy of the known-working ROM boot image; compare with a
  separately obtained candidate image if available. It does not flash or modify
  images. It does not validate AVB, DTB selection, ramdisk contents, bootloader
  acceptance or vendor compatibility. No real ROM image was tested in this step.
- DONE: inspector source added; earlier #131 build/package pass applies only to
  2e0402c1. PARTIAL: NVT/Tianma MP v2.1, UFS/ICE, boot-chain compatibility.
  NOT DONE: physical boot to home, ION/KGSL port and runtime, remaining boards,
  display/touch and storage/power runtime. LZ4/EROFS and BakaSU unchanged.
- Next: compare the known-working boot image and candidate boot packaging,
  then use a failing 5.15 boot trace to prioritize the first actual failure.
  No new CI or device boot pass claimed.

### Boot image comparison follow-up — 2026-12-20
- DONE (source only): scripts/compare_android_boot_v01.py compares v0/v1
  header version, page size and kernel/ramdisk/second payload hashes using the
  read-only inspector. Run with reference and candidate image paths. Differences
  are informational, not a pass/fail compatibility verdict.
- No actual image comparison or CI test was performed for this change. The
  comparator does not check cmdline, DTB handoff, AVB or vendor ABI.
- PARTIAL: boot-chain integration, MP v2.1 static checks, UFS/ICE.
- NOT DONE: physical boot to home, ION/KGSL port, runtime display/touch,
  storage/power validation and other board variants. LZ4/EROFS and BakaSU
  manual hook unchanged. #131 applies only to 2e0402c1.
- Next: compare the known-working ROM boot image against the actual candidate
  and obtain the failing 5.15 boot trace before selecting a boot fix.

### Boot-first source review — 2026-12-20
- Rechecked the Beryllium fragment: UFS QCOM and QMP PHY, external initramfs/gzip, devtmpfs (init-controlled mount), Novatek panel/touch and timestamped printk are requested. These are fragment requests, not proof of resolved dependencies or device operation.
- No new kernel behavior or boot fix was applied in this review. The known-working 4.9 boot image and a failing 5.15 early-boot trace have not been compared in this step.
- DONE: existing static checks and packaging as recorded above. PARTIAL: vendor boot contract, display/touch and UFS/ICE. NOT DONE: validated ION/KGSL, physical boot to home, remaining boards, runtime storage/power validation. Upstream LZ4 1.11.1 remains unported; BakaSU manual hook remains the intended integration.
- Next priority: compare the actual boot image/ramdisk and DT handoff against the working ROM, then use the first failing 5.15 trace to select a targeted fix. Do not infer a boot pass from CI.


### Owner confirmation — 2026-12-20
- Owner confirms the previously discussed boot.img and ZIP boot successfully on their device. Treat these as known-working reference artifacts, not evidence that the 5.15 candidate boots.
- Preserve the reference unchanged. Exact artifact hashes, matching ROM/build identity and a failing 5.15 boot trace have not been established in this update. Compare boot contracts before selecting a source fix.
- No new physical boot, driver port, or CI pass is claimed by this note.

### Boot-first header comparison — 2026-12-20
- 70d1c032: boot v0/v1 inspector now reports load addresses, board name, cmdline and recovery DTBO metadata/hash.
- 670ffa52: comparator includes these fields alongside payload hashes. Differences are informational, not proof of incompatibility.
- No actual reference/candidate image comparison or CI run has been verified for these changes. No kernel boot behavior changed.
- DONE: source-level comparison tooling and prior static build checks. PARTIAL: boot contract, NVT/Tianma, UFS/ICE. NOT DONE: validated ION/KGSL, physical boot to Android, display/touch and storage/power runtime, other boards.
- Next: compare the known-working boot.img with the actual 5.15 candidate, then obtain a failing 5.15 early-boot trace before choosing a fix. Preserve LZ4/EROFS and BakaSU manual hook.

### Boot-first follow-up — 2026-12-20
- Commit 28699b0f adds synthetic v0/v1 boot-header inspector and comparator regression tests in scripts/test_boot_image_contract.py. Run with python3 scripts/test_boot_image_contract.py. No real boot images are included or tested; CI execution has not been verified.
- DONE: source-level regression test coverage added; previous build/package pass #131 applies only to 2e0402c1.
- PARTIAL: NVT/Tianma MP v2.1, UFS/ICE and ROM boot contract. NOT DONE: physical boot, validated ION/KGSL, display/touch and storage/power runtime, remaining boards.
- No kernel boot behavior changed in this step. Next: compare actual known-working and candidate boot images and obtain a failing 5.15 boot trace before choosing a targeted fix. Preserve LZ4/EROFS and BakaSU manual hook.

### Boot contract regression follow-up — 2026-12-20
- Commit 07de4f21 adds synthetic tests for changed load addresses and
  command line, and valid/out-of-bounds v1 recovery DTBO payloads.
- Source change only; tests and CI have not been run for this commit.
  No kernel behavior changed and no physical boot pass is claimed.
- DONE: regression test source and existing static/build checks as recorded.
  PARTIAL: NVT/Tianma MP v2.1, UFS/ICE and ROM boot contract.
  PENDING: real image comparison and failing 5.15 boot trace; physical
  boot to home, ION/KGSL port, display/touch and storage/power runtime,
  other boards. LZ4/EROFS and BakaSU manual hook unchanged.

### CI boot contract regression — 2026-12-20
- Commit 5cae1577 adds execution of scripts/test_boot_image_contract.py
  to build-kernel.yml before dependency installation. CI result not yet
  verified. This runs synthetic tests, not real boot image comparisons.
- DONE: regression tests wired into CI; prior static checks and packaging
  as recorded above. PARTIAL: NVT/Tianma MP v2.1, UFS/ICE, ROM boot contract.
- PENDING: physical boot to home, real image comparison and failed 5.15
  trace, ION/KGSL port, runtime display/touch and storage/power, other boards.
  No kernel behavior changed. LZ4/EROFS and BakaSU manual hook unchanged.

### Device test report: build #139 — 2026-12-20
- Owner reports #139 still fails to boot: POCO logo blinks and returns to a stuck logo. Physical boot failure confirmed by owner; exact failure stage and cause unknown.
- GitHub Actions #139 (07de4f21) completed successfully; this is not a device boot pass. Do not treat #139 as bootable.
- Priority: recover with known-working boot image if needed; obtain early boot logs (pstore/ramoops or recovery-accessible last_kmsg if available) and compare actual #139 boot image with known-working ROM boot image. No targeted fix or new boot pass claimed. Preserve NVT/Tianma MP v2.1 priority.


## Latest build verification — 2026-12-22

- GitHub Actions **#203** completed SUCCESS for source commit `9c2cab9d95f76feff5dca279ce8a09b8f609c9cf`.
- Verified checks: donor board matrix, KGSL fail-closed gate, staged ION ABI gate, kernel configuration/build, Beryllium board identity, Novatek DT checks, UFS static DT checks, reserved-memory/pstore checks, appended-DTB audit, ZIP integrity and exact payload comparison.
- Appended-DTB audit reports exactly one FDT in the flashable payload, selected as Xiaomi Pocophone F1 with board `[69, 0]` and MSM `[321, 131073]`.
- Artifact: `SynThink-5.15-Beryllium-release`, 86,783,242 bytes; includes `SynThink-5.15-Beryllium.zip` (21,201,345 bytes), `Image.gz` and diagnostic reports.
- This is BUILD/PACKAGE + STATIC-DTB PASS only. The artifact is not a device boot pass. KGSL and ION remain disabled/unported; no graphics or vendor ABI runtime claim is made.
- Branch head has subsequently advanced through documentation-only commits `e3a8b174` and `f5619ba1`; no later kernel payload rebuild is implied by those documentation commits.


## Latest update — 2026-12-22 (GVO build and EBBG overlay correction)

- Action #228 completed **SUCCESS** on commit
  `16029654ff65e29dfb67716c7b1949a9de5d152f`. The job passed board matrix,
  KGSL and ION safety gates, kernel configuration, kernel compilation,
  output checks, appended-DTB audit, recovery ZIP packaging and artifact upload.
- Artifact: `SynThink-5.15-Beryllium-release`, 86,780,873 bytes,
  SHA-256 digest recorded by GitHub as
  `c1ca864bbd39e5d122ff738a5809b8b4992963009f6343d285155bbbc65a4c6c`.
  Artifact expires 2027-01-21. This artifact predates the EBBG overlay
  correction below and is not the newest source snapshot.
- Follow-up source audit found the experimental EBBG overlay inherited the
  base GVO panel's GPIO35 VCI regulator, while the FT8719 driver requests
  `vddio`, `vddpos`, and `vddneg`. Corrected the overlay to delete
  `vci-supply`, bind `vddpos` to LAB and `vddneg` to IBB, and remove
  GVO-only TE/pinctrl properties.
- Added CI assertions for those EBBG overlay overrides. The corrected source
  is committed, but its new CI run must pass before treating that overlay
  change as build-verified.
- KGSL/Adreno 630 remains deliberately disabled and unported for 5.15;
  legacy ION allocator remains unported. Do not enable either from config
  alone. Physical POCO F1 boot and display/touch/GPU runtime remain untested.

## Latest checkpoint — 2026-12-22 (Build #267)

- Branch: `recovery/hydra-dump-write`.
- Build #267 commit: `1fedd0f0c161159918dd4f9d2df2d6e2ed9b91b8`.
- The resolved configuration stage passed. The PMIC/RPMh dependency chain is now selected, including `CONFIG_COMMON_CLK`, `CONFIG_COMMON_CLK_QCOM`, `CONFIG_QCOM_CLK_RPMH`, RPMh regulator/power-domain support, SPMI PMIC arbiter and PMIC pinctrl. The CI assertions for these symbols all passed.
- At the time of this update, the kernel compile is still running. No build/package pass or hardware boot pass is claimed yet.
- The current main Beryllium DTS selects Tianma NT36672A video mode, with VDDIO from PM8998 L14 and panel bias from LAB/IBB. This replaces the stale GVO panel description in the earlier boot-chain note.
- The recovery package workflow appends five raw FDT blobs after the gzip kernel and runs `scripts/audit_appended_dtb.py` plus `scripts/verify_recovery_package.py`. The five board IDs are included, but all wrappers currently share the same main hardware DTS baseline; do not equate five IDs with five independently ported hardware revisions.
- ROM-side storage baseline remains first-stage EXT4 mounts for system/system_ext/vendor and EXT4/F2FS userdata alternatives with ICE. No evidence in the extracted ROM contract currently establishes a `super`/logical-partition layout; Device Mapper kernel support alone is not evidence of dynamic partitions.
- Documentation synchronized in commits `6be1c0f7` (`BOOT_CHAIN_COMPATIBILITY.md`) and `081fd72c` (`recovery/README.md`). These documentation-only commits do not trigger the kernel build workflow.


### SMMU / splash handoff source guard — 2026-12-22

- Re-checked the Linux 5.15 Qualcomm SMMU path against the upstream
  Beryllium splash-framebuffer failure history.
- The target already has `qcom_smmu_cfg_probe()`: valid bootloader SMR
  entries are captured into software SMR/S2CR state before the core SMMU
  reset, preserving BYPASS stream behavior through reset.
- The Beryllium DTS keeps Apps SMMU enabled and reserves the splash
  framebuffer at `0x9d400000..0x9f800000` as `no-map`.
- Added `scripts/verify_beryllium_smmu_handoff.py` and wired it into the
  build workflow. This is a source-regression guard only; it is not a
  runtime fix or proof of boot success.
- Do not disable Apps SMMU globally or change framebuffer addresses without
  device evidence. SMMU/splash remains a candidate for the black-screen
  symptom, not a confirmed root cause.
- Next diagnostic gate remains pstore/ramoops from the failed 5.15 boot or
  early UART/bootloader trace. Build/package pass and physical boot pass
  remain separate.
