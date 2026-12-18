# SynThink-5.15 — Build & Compatibility Audit

Last audited: 2026-12-18 (latest repository review)  
Device: POCO F1 (Beryllium), Qualcomm Snapdragon 845  
Kernel target: Linux 5.15  
ROM target: user's existing Android ROM/vendor environment reporting Linux 4.9  
Release target: one Beryllium-only TWRP/OrangeFox recovery ZIP; installer writes the boot partition only.

## Verified milestones

### CI run #23
- Run ID: `50241664719`; commit: `14b379c2da4800cfcdd2d22afda0cdb3b22b59d2`.
- Result: SUCCESS; all build, output verification, BakaSU Manager download, ZIP packaging and artifact upload steps passed.
- Artifact: `SynThink-5.15-Beryllium-release`, ID `17202604391`, 100,916,504 bytes, expires 2027-01-17.
- This is another successful build/package on its exact commit; it predates the latest touchscreen compatible/FTS changes.

### CI run #22
- Run ID: `50237751071`; commit: `c8c4602fb1209be6e60f94f40b8a9de2ddd2875d`.
- Result: SUCCESS.
- The workflow built Image.gz, DTBs and modules; downloaded the BakaSU Manager APK; packaged and validated one AnyKernel3 recovery ZIP; uploaded the release artifact.
- Artifact: `SynThink-5.15-Beryllium-release`, ID `17201628553`, approximately 100.9 MB, 30-day retention.
- Build log verified ThinLTO and BakaSU Manual Hook config, including the three AUTO hook options.
- This is a CI build/package success for that commit only. It does not establish boot or runtime compatibility on a physical phone.

### BakaSU / toolchain
- Toolchain: ZyC Clang 15.0.7-20260801, downloaded with SHA-256 verification.
- BakaSU source pin: `8b98ae9133db451b18069e162fd888742f7d2dd3`.
- Manual Hook config and required hook checker passed in run #22.
- Manager APK is downloaded from the user's supplied nightly.link workflow on branch `main`; it is not pinned to the kernel source revision.
- Magisk compatibility is expected to be generic kernel compatibility, but has not been runtime-tested on the target ROM.
- BakaSU Manager/root operation has not been tested on the phone.

### Build and packaging
- ThinLTO explicitly selected; FullLTO explicitly disabled.
- EROFS/LZ4 in-place guard checks passed in run #22. Linux 5.15 native LZ4 remains in use; upstream LZ4 v1.11.1 is not treated as a drop-in replacement.
- AnyKernel3 installer is configured for Beryllium and the boot partition only. It does not flash System, Vendor, Product, Data or Super.
- System-Ext is a ROM partition/layout target, not a filesystem feature. EROFS support alone does not prove System-Ext ROM compatibility.

## Latest source changes (CI verification pending)
- Current main: `4823157f75e0fa6e5a471fda726b39ffebd5ef2f`.
- Build #25 (`2f27b2b`) remains reported in progress by GitHub; its job log download currently returns an expired/missing log blob. Build #31 for current main is queued/pending behind the repository's concurrency group. No successful CI result yet includes the current touchscreen changes.
- Mainline Linux has separate Beryllium Tianma and EBBG DTS files. EBBG requires the `ebbg,ft8719` DRM panel driver, panel-specific supplies/reset/DSI setup and a matching FTS node at I2C 0x38. The current repository has not yet ported this panel driver or produced that EBBG DTB.

- Corrected the Beryllium Tianma touchscreen DT compatible from the erroneous `novatek,nt36525` to `novatek,nt36672a`.
- Added `novatek,nt36672a` to the current NT36xxx driver's OF match table. Its chip-ID table already contains NT36672A support.
- Added upstream EDT FT5452 (5-point) and FT8719 (10-point) match data/compatibles and enabled `CONFIG_TOUCHSCREEN_EDT_FT5X06=y`.
- Added CI assertions for these driver/config/DT matches.
- These are source/configuration changes, not proof of touchscreen operation. The latest build must pass before calling them compile-verified.

## Touchscreen hardware map and limits

- Upstream Beryllium device-tree references distinguish the panel variants: Tianma uses Novatek NT36672A; EBBG uses FocalTech FT8719.
- The current in-tree Beryllium DTS is a combined downstream-style board DTS describing a Tianma panel and NT36672A touch node at I2C address 0x62. It is the default NVT target; it is not yet split into the mainline-style common/Tianma/EBBG device trees.
- EBBG/FT8719 uses a separate `ebbg,ft8719` DRM panel and touchscreen at I2C address 0x38, with panel power sequencing, reset/IRQ GPIOs, regulator and pinctrl requirements. Mainline provides `panel-ebbg-ft8719.c` and a separate `sdm845-xiaomi-beryllium-ebbg.dts`; these are not yet ported into this 5.15 branch.
- FT5452 and FT8719 are now recognized by the generic upstream EDT driver. This does NOT import the Chimera vendor firmware-upgrade routines, controller-specific firmware blobs, ESD handling, or the complete vendor gesture stack.
- No standalone EBBG/FTS DTB is included in the current release.
- DT2W/DT2S is NOT yet implemented and verified for either the current NVT driver or FTS driver.
- Do not combine both touch controllers as active nodes in one production DTB.

## Outstanding engineering work

1. Port the proper FocalTech vendor driver from the Beryllium reference to Linux 5.15, including FT5452 and FT8719 firmware upgrade paths, with firmware provenance/licensing and compatibility checks.
2. Port the mainline EBBG FT8719 DRM panel driver to the 5.15 DRM/MIPI-DSI API; add Kconfig/Makefile entries, panel binding, and a separate EBBG DTB. Keep Tianma/NT36672A as the NVT variant.
3. Implement and test DT2W/DT2S independently for NVT and FTS, including suspend/resume, wake IRQ and power sequencing.
4. Review System-Ext ROM compatibility against the actual vendor boot image, DTB expectations, module ABI, ramdisk and AVB/dm-verity behavior. Do not infer compatibility from the ROM's reported Linux version alone.
5. Audit and validate CPUFreq/idle, GPU/adreno, devfreq, memory management, zRAM/swap, LMK, thermal sensors/cooling, camera/media, display/MDSS/DSI, USB/OTG/file transfer, charging/PMIC, storage, audio and power management against the actual ROM/vendor interface.
6. Verify recovery ZIP compatibility with TWRP and OrangeFox, correct boot image format and safe backup/rollback behavior.
7. Run complete build and packaging CI after the latest changes, then physical device boot and runtime tests.

## Current validation matrix

| Area | Status |
|---|---|
| Linux 5.15 build and ZIP at run #22 commit | CI SUCCESS |
| BakaSU Manual Hook at run #22 commit | CI/checker SUCCESS |
| ThinLTO at run #22 commit | Config verified |
| Latest NT36672A/FTS ID changes | CI pending |
| FT5452/FT8719 vendor firmware upgrade | Not integrated |
| NVT DT2W/DT2S | Not implemented/verified |
| FTS DT2W/DT2S | Not implemented/verified |
| Separate NVT and FTS DTBs | Not yet produced |\n| EBBG FT8719 DRM panel driver | Not yet ported |
| System-Ext ROM compatibility | Not verified |
| Magisk runtime | Not tested |
| BakaSU runtime | Not tested |
| Camera/GPU/thermal/USB/charging/memory runtime | Not tested |
| Physical POCO F1 boot | Not tested |

## Validation policy

Every report distinguishes source-reviewed, config-verified, CI-built, package-verified and device-tested. A successful CI run is never described as proof of device boot or feature operation.
