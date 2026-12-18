# SynThink-5.15 project status

Updated: 2026-12-19
Target device: Xiaomi POCO F1 (Beryllium / Snapdragon 845)
Target environment: user's existing Android ROM/vendor stack reporting Linux 4.9
Kernel branch: `main`

## Build baseline

- Latest source commit audited: `de999dde6bd8748a2e4757a2add4f2f095832734`.
- GitHub Actions build #36: SUCCESS.
- Build job steps: Clang download/hash verification, BakaSU setup, Kconfig validation, LZ4/EROFS guard checks, kernel build, DTB/modules output checks, manager APK collection, AnyKernel3 ZIP packaging, ZIP integrity test, artifact upload: all SUCCESS.
- A successful CI build is not a physical boot test and does not establish compatibility with a Linux 4.9 vendor stack.

## Implemented / present in source

- Linux 5.15 arm64 kernel tree and Beryllium target config.
- ZyC Clang 15.0.7-20260801 download with SHA-256 verification.
- ThinLTO enabled; FullLTO explicitly disabled.
- BakaSU Manual Hook integration pinned to commit `8b98ae9133db451b18069e162fd888742f7d2dd3`; CI setup succeeds.
- Native kernel LZ4 compression, HC compression, and decompression Kconfig enabled.
- EROFS support and its in-place decompression margin guard.
- Novatek NT36xxx touchscreen driver and Tianma/NVT DT compatible.
- EDT FocalTech driver has FT5452 and FT8719 compatible entries and contact-count data; this is generic EDT protocol support, not the donor FTS vendor driver or its firmware updater.
- CI packages one AnyKernel3 recovery ZIP and validates its ZIP structure.

## Not complete / must not be advertised as complete

### Boot and ROM compatibility
- No physical-device boot validation has been recorded.
- Linux 5.15 to Linux 4.9 vendor compatibility remains unproven; validate DT, vendor modules, symbols/ABI, initramfs/ramdisk expectations, boot image layout, and required vendor interfaces.
- CI build success is not proof that the kernel boots.

### Touchscreen and display variants
- Full FocalTech vendor driver port from SynThinkV1-5.4: NOT DONE.
- Safe FT5452 and FT8719 chip/project detection and firmware upgrade dispatch: NOT DONE.
- FT8719 firmware/pramboot provenance and hardware/project allowlist validation: NOT DONE.
- EBBG panel driver, independent EBBG DTB and correct panel power/DSI sequence: NOT DONE.
- Separate Tianma/NVT and EBBG/FTS boot targets/package selection: NOT DONE.
- Independent DT2W and DT2S for NVT and FTS, including IRQ wake and suspend/resume validation: NOT DONE.
- FT5452 is generic support only; do not bind it to Beryllium EBBG by default without verified hardware identity.

### Root and kernel subsystems
- BakaSU source setup and Manual Hook Kconfig: CI verified; runtime root grant/manager operation: NOT device-tested.
- Magisk compatibility: NOT device-tested.
- CPU/GPU, memory, thermal, camera, USB/data transfer/charging, and stutter behavior: require per-subsystem audit, build validation, and device tests before being marked complete.
- Recovery ZIP currently packages the configured default Beryllium Image.gz-dtb; it is not yet a verified dual-panel selector package.

### Compression
- Upstream LZ4 v1.11.1 kernel port: NOT DONE. The v4 18-patch kernel integration series has been reviewed; the branch only has the EROFS margin guard, not the vendor source import/API migration. See `LZ4_1.11.1_PORTING_AUDIT.md`.
- Existing kernel LZ4 Kconfig options are enabled, but they do not mean upstream v1.11.1 is installed.

## Next integrated work phases

1. Port and validate LZ4 v1.11.1 with all required kernel API, pre-boot, zram, F2FS, EROFS and test updates.
2. Port FTS vendor code with safe chip/project detection and firmware allowlisting; keep auto-flash disabled until verified.
3. Add EBBG display/panel and split DTB from Tianma/NVT; implement per-variant DT2W/DT2S.
4. Audit BakaSU/Magisk runtime hooks and kernel subsystem coverage.
5. Add a dual-variant recovery package only after both DTBs, panel paths, and boot targets are verified.
6. Run CI for the integrated commit, inspect logs/artifacts, then request hardware boot evidence only when necessary.

## Reporting rule

Every feature must be tracked as one of: source present, config enabled, CI compiled, package included, device tested. These states are not interchangeable.
