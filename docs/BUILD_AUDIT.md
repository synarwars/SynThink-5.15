# SynThink-5.15 — Build & Compatibility Audit

Last audited: 2026-12-18
Device: POCO F1 (Beryllium), Qualcomm Snapdragon 845
Kernel target: Linux 5.15
ROM target: existing Android ROM/vendor environment reporting Linux 4.9
Release target: one Beryllium recovery ZIP for TWRP/OrangeFox; installer targets boot only.

## Latest verified CI

- Workflow run: #34, run ID `50245721691`.
- Source commit: `ea3f5d04f1f4416e2cf6b3ae98b616d90c0f2ca1`.
- Result: SUCCESS. Build, DTB/modules build, output checks, BakaSU Manager download, recovery ZIP creation/ZIP integrity test, and artifact upload all completed.
- Artifact: `SynThink-5.15-Beryllium-release`, ID `17204673604`, 101,010,151 bytes; expires 2027-01-17.
- Artifact digest: `sha256:5e3b2e5b1229c9ee97ba7f73bea7d1f98d9e5500872523a30e87fbe712d70566`.
- CI success proves this commit compiles and packages. It does not prove physical boot, touchscreen operation, ROM/vendor ABI compatibility, charging, camera, or runtime stability.

## Verified source/build configuration

- ZyC Clang 15.0.7-20260801 is downloaded and SHA-256 verified by CI.
- BakaSU source is pinned to `8b98ae9133db451b18069e162fd888742f7d2dd3`; Manual Hook setup runs in CI.
- ThinLTO is selected; FullLTO is explicitly disabled.
- EROFS is enabled. Linux 5.15 native LZ4 remains in use with the EROFS in-place safety checks.
- Current config enables the generic EDT FT5x06 driver and NT36xxx driver.
- Current NVT driver recognizes `novatek,nt36672a`; current Beryllium DTS describes the Tianma/NT36672A touch configuration.
- Current generic EDT driver recognizes `focaltech,ft5452` and `focaltech,ft8719` identifiers. This is not equivalent to the vendor FTS firmware-upgrade driver.
- AnyKernel3 packages one Beryllium ZIP and configures boot-partition-only flashing. Inspect the ZIP and target recovery/device before any flash.

## Touch hardware mapping

| Display variant | Touch controller | Expected DT identity | I2C address | State |
|---|---|---|---:|---|
| Tianma | Novatek NT36672A | `novatek,nt36672a` in current downstream DTS; upstream uses `novatek,nt36672a-ts` | verify against exact board DTS | current default NVT path |
| EBBG | FocalTech FT8719 | `focaltech,ft8719` | 0x38 | separate panel/DTB not yet integrated |

FT5452 is present in the donor vendor driver source, but must not be assumed to be the POCO F1 EBBG controller. Identify the physical panel/controller revision before enabling firmware flashing or assigning a production DT compatible.

## Not yet complete

1. Full FocalTech vendor driver port from `SynThinkV1-5.4`, including FT5452 and FT8719 firmware-upgrade code, ESD handling, gesture path, and required headers. Firmware blobs require provenance/license review and chip/project matching.
2. Separate EBBG FT8719 DRM panel driver, panel supplies/reset/DSI/backlight sequence, and EBBG DTB. Current release DTB is not a two-variant package.
3. Independent DT2W/DT2S implementation and suspend/resume + IRQ-wake validation for NVT and FTS.
4. Separate NVT/Tianma and FTS/EBBG build targets and package selection. Never activate both touch controllers on one production DTB.
5. Verify the ROM's boot image format, boot/vendor_boot arrangement, DTB/DTBO selection, vendor module ABI, required symbols, ramdisk/init expectations, AVB and recovery behavior. A ROM reporting Linux 4.9 does not alone establish that a 5.15 kernel can boot it.
6. Audit CPUFreq/idle, Adreno GPU/devfreq, memory/zRAM/LMK, thermal sensors/cooling, camera/media, display/DSI, USB/OTG/data transfer, PMIC/charging, storage, audio and power management against this exact ROM/vendor stack.
7. Runtime test BakaSU and Magisk compatibility; neither has been proven on the target phone.
8. Physical-device cold boot, reboot, suspend/resume, touch, display, charging, USB, camera, thermal and sustained-load testing.

## Validation matrix

| Area | Status |
|---|---|
| Kernel build + DTBs/modules on commit above | CI SUCCESS |
| Single recovery ZIP + ZIP integrity | CI SUCCESS |
| ThinLTO configuration | CI config/build verified |
| BakaSU Manual Hook setup | CI setup/config verified; phone runtime untested |
| Magisk runtime compatibility | Not tested |
| NVT NT36672A basic driver path | Source/config/CI build verified; phone untested |
| FTS FT5452/FT8719 generic EDT IDs | Source/config/CI build verified; vendor firmware upgrade absent |
| FTS vendor firmware upgrade | Not integrated |
| EBBG panel driver + separate DTB | Not integrated |
| NVT DT2W/DT2S | Not implemented/verified |
| FTS DT2W/DT2S | Not implemented/verified |
| Linux 4.9 ROM compatibility | Not verified on target ROM |
| Camera/GPU/thermal/USB/charging/memory runtime | Not tested |
| Physical POCO F1 boot | Not tested |

## Work sequence

- Phase 1: port FTS vendor sources and required Kconfig/Makefile/header dependencies; review firmware provenance and chip IDs.
- Phase 2: port EBBG panel + split Tianma/EBBG DTBs and make the release package variant-aware.
- Phase 3: implement independent NVT and FTS DT2W/DT2S suspend/resume paths.
- Phase 4: compatibility audit of the exact ROM/vendor boot chain and subsystem interfaces.
- Phase 5: build both variants, package one recovery ZIP with a safe variant selector, then physical-device validation.

## Reporting policy

Track source integration, config activation, CI compilation, package validation, and physical-device testing as separate states. Never report a feature as complete based on a successful compile alone.
