# SynThink-5.15 — Build & Compatibility Audit

Last audited: 2026-12-18  
Target: POCO F1 (Beryllium), Snapdragon 845  
Primary ROM target: existing Android ROM/vendor environment reported as Linux 4.9  
Kernel target: Linux 5.15  
Installer target: one Beryllium-only recovery ZIP (TWRP/OrangeFox), System-Ext ROM compatibility; flash boot partition only.

## Verified in repository / CI

- ZyC Clang 15.0.7-20260801 download and SHA-256 verification passed in Actions run #16.
- BakaSU source pin: `8b98ae9133db451b18069e162fd888742f7d2dd3`.
- BakaSU reports version code 35304 and version name `v4.2.0-rc3-8b98ae91` in build #16 logs.
- BakaSU Manual Hook configuration was accepted by Kconfig.
- ThinLTO configuration checks passed: `CONFIG_LTO=y`, `CONFIG_LTO_CLANG=y`, `CONFIG_LTO_CLANG_THIN=y`.
- EROFS/LZ4 in-place safety guard checks passed in build #16.
- Recovery workflow currently targets only `/dev/block/bootdevice/by-name/boot`; it does not flash System, Vendor, Product, Data, or Super.
- BakaSU Manager is downloaded from the user-approved nightly.link URL on branch `main`; it is not pinned to the kernel source commit.

## Current blocking failure

GitHub Actions run #16 (run ID 50233393582) failed during kernel compilation. BakaSU's own `kernel/tools/manual_hook_check.mk` reports:

`You lost ksu_handle_execveat hook in your kernel`

This means the BakaSU source/configuration is present, but the Linux 5.15 `fs/exec.c` manual hook integration is incomplete. Do not describe BakaSU root as integrated/working until the required hooks are implemented and the kernel builds. Add the hook according to the pinned BakaSU manual integration guide and preserve the required call ordering/error handling; do not bypass or weaken the checker.

## Current state — not yet verified

- Kernel compilation: FAILED (run #16).
- Image.gz / DTB / modules: not produced by run #16.
- Recovery ZIP: not produced by run #16.
- BakaSU Manager APK artifact: not produced by run #16 (download step skipped).
- Device boot on the user's ROM: NOT TESTED.
- System-Ext compatibility: NOT YET VERIFIED. System-Ext is a ROM partition/layout target, not equivalent to enabling EROFS. Installer only flashes boot.
- Magisk compatibility: NOT YET VERIFIED.
- BakaSU runtime/root: NOT YET VERIFIED.

## Work queue (ordered)

1. Complete BakaSU Manual Hook integration for Linux 5.15, beginning with `ksu_handle_execveat` in `fs/exec.c`; rerun the BakaSU hook checker and resolve every reported missing/incompatible hook. Keep pinned BakaSU revision unchanged unless explicitly approved.
2. Confirm final config for Android ROM requirements, including EROFS, EXT4, F2FS, dm-verity/AVB expectations, modules, and device-specific boot requirements. Do not infer System-Ext support from EROFS.
3. Audit Beryllium device tree, panel/touch, display, GPU, CPU, thermal, memory, camera, USB/charging, audio, storage and power drivers against the intended ROM/vendor interface.
4. Add FTS FT5452 and FT8719 support only after confirming the actual device IDs, source compatibility and reset/IRQ/pinctrl requirements.
5. Provide separate NVT and FTS DT2W/DT2S variants. Keep each variant's touch driver and device-tree wiring internally consistent; do not combine both touch stacks into one ambiguous build.
6. Complete build, DTB/module checks, AnyKernel3 ZIP validation and artifact upload.
7. Validate on-device boot, touch, display, charging, USB file transfer, camera, thermal, memory pressure, stutter and root. CI success is not device validation.

## Validation policy

Every status update must distinguish source-reviewed, config-verified, CI-built, package-verified and device-tested. Never claim a feature works based only on a config symbol or successful compilation.
