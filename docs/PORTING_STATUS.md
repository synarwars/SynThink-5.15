# SynThink 5.15 — Porting status

Last consolidated from existing evidence: 2026-12-19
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
| Beryllium board DTBs | BLOCKED / PARTIAL | Current 5.15 DTS describes MP v2.1 only. Port and build all five board-ID/MSM-ID variants before calling the package universal across Beryllium revisions. |
| Tianma + Novatek | PARTIAL | Current 5.15 tree has Tianma NT36672A and NT36xxx driver; static validation exists. Runtime firmware path and panel/touch behavior remain unverified. |
| EBBG + FocalTech | NOT PORTED AS A COMPLETE PAIR | ROM audit identifies EBBG panel variants and vendor FocalTech binding. Current 5.15 source does not establish complete panel/touch support. Port only as a coherent driver + binding + DTS + power-sequencing set. |
| Adreno 630 KGSL | NOT PORTED | Current target lacks KGSL core/UAPI. DRM MSM is not a KGSL substitute. Use version-matched 5.10 KGSL donor lineage and 4.9 Beryllium behavior reference; reconcile ION/DMA-BUF, SMMU, GMU, firmware, clocks, power and DT. |
| Firmware inventory | PARTIAL | ROM audit found Adreno 630 firmware names. Verify exact paths and hashes against the 5.15 driver requests. Novatek firmware references still need a confirmed source/path. |
| UFS, ICE, encryption and mounts | PARTIAL | ROM contract extracted. Confirm resolved 5.15 config and actual drivers/DT support; 4.9 modules must not be assumed loadable. |
| Thermal, CPU frequency and power | NOT VERIFIED | Audit resolved config, TSENS/PMIC sensors, OPP/CPR/DCVS, cooling and charger paths against ROM behavior. |
| Vendor 4.9 module ABI | NOT COMPATIBLE BY ASSUMPTION | Build required drivers into 5.15 or port compatible implementations. Do not ship 4.9 .ko modules into 5.15. |
| BakaSU Manual Hook | BUILD CONFIG VERIFIED | Pinned integration and Kconfig checks pass in CI; runtime root grant still untested. |
| Recovery ZIP / Image.gz-dtb | BUILD VERIFIED | CI #61 passed including package and payload checks. Physical recovery flash and boot remain untested. |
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
