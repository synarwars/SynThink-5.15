# SynThink

Linux 5.15 kernel for Xiaomi POCO F1 (Beryllium / Snapdragon 845).

## Kernel source

- Base: [pundiramit/linux](https://github.com/pundiramit/linux)
- Branch: `beryllium-android-5.15`
- Pinned source commit: `4eaf18d718c10712d1b70dc6f7b0faac5005a3ac`
- Kernel identity: `SynThink`
- Recovery author: `by @synarwars`

The repository keeps the complete Linux kernel source tree in the standard kernel layout.

## Build configuration

Toolchain: [ZyC Clang 15.0.7-20260801](https://github.com/ZyCromerZ/Clang/releases/tag/15.0.7-20260801-release)

- Archive: `Clang-15.0.7-20260801.tar.gz`
- SHA-256: `f47fea846f9acbea579f27407355fc769d34fa197fff9bab5da75982e9dbe7fa`
- LLVM commit: `8dfdcc7b7bf66834a761bd8de445840ef68e4d1a`

Requested build command interface:

```sh
make O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 gki_defconfig
make O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 -j"$(nproc --all)"
```

ThinLTO is mandatory in `arch/arm64/configs/beryllium_gki.fragment`:

```config
CONFIG_LTO=y
CONFIG_LTO_CLANG=y
CONFIG_LTO_CLANG_THIN=y
```

## BakaSU

Kernel integration is pinned to BakaSU commit `8b98ae9133db451b18069e162fd888742f7d2dd3`, with `CONFIG_KSU=y` and the Manual Hook choice enabled. The CI runs `scripts/setup-bakasu.sh` to place the BakaSU kernel component in `drivers/kernelsu` and then verifies the resolved Kconfig values.

The [BakaSU Manager debug build](https://nightly.link/Baka-SU/BakaSU/workflows/build-manager/main/Manager-debug.zip) is also collected as a separate APK artifact. The manager APK is userspace; it is not itself the kernel root implementation.

## LZ4

**Current state: upstream LZ4 v1.11.1 is NOT yet integrated into the kernel implementation.**

The active `lib/lz4` code is still the legacy Linux kernel-adapted fork. The existing `CONFIG_LZ4_COMPRESS`, `CONFIG_LZ4HC_COMPRESS`, and `CONFIG_LZ4_DECOMPRESS` settings enable those kernel APIs; they do not identify the implementation as upstream v1.11.1. The EROFS in-place margin guard is a compatibility safeguard, not proof that the v1.11.1 codec has been imported.

The port is tracked in [LZ4 1.11.1 porting audit](docs/LZ4_1.11.1_PORTING_AUDIT.md). It must bring the upstream sources into the kernel through the kernel-specific build glue and update every affected caller/API (including the pre-boot decompressor, zram, F2FS, and EROFS) before it can be called complete. Do not replace kernel files with the userspace library or claim v1.11.1 support until the full port builds and its compression/decompression tests pass.

## Recovery package

CI produces one AnyKernel3 ZIP for POCO F1 / Beryllium, intended for TWRP and OrangeFox. The installer prints one SynThink banner and the author line once. The kernel image and Beryllium DTB are packaged together as `Image.gz-dtb`.

## Current boot compatibility investigation

The complete ArrowOS 13 boot image analysis, 17-DTB inventory, five Beryllium
board identities, current DTS/panel/touch/GPU/ION/pstore findings, failed-boot
diagnostic limits, repository change log, CI checks, and remaining work are
recorded in
[`docs/ARROWOS13_BOOT_COMPATIBILITY_AUDIT.md`](docs/ARROWOS13_BOOT_COMPATIBILITY_AUDIT.md).

Key checkpoint: the supplied ArrowOS boot image contains a gzip kernel followed
by 17 FDT blobs. The MP v2.1 identity in the current target DTS matches the
reference image. The current AnyKernel package still carries a single selected
MP v2.1 DTB, and the appended-payload audit checks its structure and identity.
This is not proof that the bootloader accepts the package or that the phone
boots. The POCO-logo reboot loop remains unresolved; do not treat this branch
as a confirmed bootable release.

## Compatibility target and validation

Target: booting on the user's existing Android ROM/vendor environment that reports Linux 4.9. A successful kernel compile and a valid ZIP are build checks, not proof of device boot or vendor ABI compatibility. Device validation remains a separate required check.


## Port status and compatibility ledger

The authoritative engineering ledger is
[`docs/PORTING_STATUS.md`](docs/PORTING_STATUS.md). The Adreno 630/KGSL
dependency and donor map is in [`docs/KGSL_PORT_PLAN.md`](docs/KGSL_PORT_PLAN.md),
and the legacy ION/Linux 5.15 compatibility audit is in
[`docs/ION_PORT_AUDIT.md`](docs/ION_PORT_AUDIT.md).

Current checkpoint: the previous full CI build and single Beryllium recovery ZIP
passed. Legacy ION/KGSL ABI headers are staged, but the ION allocator and KGSL
driver are **not** integrated. This checkpoint is not proof of GPU acceleration
or physical-device boot compatibility.
