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

## Latest work (2026-12-18, after run #16)

### Changes committed to main

- `fs/exec.c`: added BakaSU Manual Hook `ksu_handle_execveat` and `ksu_handle_post_execveat` around the Linux 5.15 `do_execveat_common()` path. This addresses the exact missing-hook error from run #16.
- `fs/open.c`: added the required `ksu_handle_faccessat` call.
- `fs/stat.c`: added `ksu_handle_stat`, `ksu_handle_newfstat_ret`, and the fstat64 hook declaration required by BakaSU's hook checker.
- `kernel/reboot.c`: added `ksu_handle_sys_reboot`.
- `arch/arm64/configs/beryllium_gki.fragment`: explicitly disables `CONFIG_LTO_CLANG_FULL` so the GKI defconfig's FullLTO setting cannot silently override the requested ThinLTO configuration.

### New CI status

- Run #17 (run ID 50237591166) started on an intermediate commit containing only the first execve hook change; it is not the complete latest tree.
- Run #20 (run ID 50237651942) was queued for the latest commit `33c43c6236e1b32c8d1e151ce4005634047b10d6`, which includes all hook and ThinLTO changes above.
- Do not treat either run as successful until run #20 completes and its logs/artifacts are checked.

- `drivers/input/touchscreen/edt-ft5x06.c`: added the upstream-compatible `focaltech,ft5452` and `focaltech,ft8719` match entries with 5-point and 10-point capability data. This is source-level driver matching only; it does not yet enable a panel DT node or prove touch operation.
- FTS support is not yet a complete standalone variant: `CONFIG_TOUCHSCREEN_EDT_FT5X06`, FTS-specific DT wiring, panel power sequencing, and DT2W/DT2S behavior still need review and integration.
- NVT `nt36xxx` remains present in the tree/config fragment, but the requested separate NVT/FTS build outputs and per-variant DT2W/DT2S controls are not yet produced.
- Latest build run #22 (run ID 50237751071) was pending for commit `c8c4602fb1209be6e60f94f40b8a9de2ddd2875d`; it includes the latest FTS ID match change. Wait for this run to complete before claiming compile success.

### Still not complete / not verified

- BakaSU Manual Hook integration is patched for the currently reported missing hooks, but is NOT yet CI-verified end-to-end.
- The required BakaSU checker must pass in the new build; do not bypass it.
- The stat hook declarations/call placement and all hook ABI details still require compiler/checker validation.
- ThinLTO is now explicitly selected in the fragment, but final generated `out/.config` still needs CI verification.
- LZ4 v1.11.1 has NOT been imported as a kernel drop-in. Keep Linux 5.15's kernel-native LZ4 implementation and the EROFS in-place safety adaptation until a complete API-compatible upstream port is reviewed and tested.
- System-Ext is the primary ROM layout target; it is not a filesystem option and cannot be certified from EROFS support alone.
- FTS FT5452 / FT8719 source integration and separate NVT/FTS DT2W/DT2S variants are NOT implemented yet.
- Camera, display/panel, GPU, CPU, thermal, memory, USB/charging, storage and power-driver compatibility remain subject to source audit and device testing.
- No final Image.gz, DTB, modules, recovery ZIP or BakaSU Manager artifact is confirmed from the latest commits.
- Device boot and runtime behavior are NOT TESTED.

## Previous blocking failure (run #16; fixes committed, awaiting CI verification)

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
