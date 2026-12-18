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

Reference release: [LZ4 v1.10.0](https://github.com/lz4/lz4/releases/tag/v1.10.0), pinned upstream commit `ebb370ca83af193212df4dcbadcc5d87bc0de2f0`.

The kernel uses its kernel-adapted LZ4 implementation in `lib/lz4` and enables the in-kernel LZ4 compression, HC compression, and decompression interfaces. The upstream userspace release is not copied over kernel code because it has different integration/API requirements. This keeps the kernel's compression interfaces and on-disk format compatibility intact; a source-level backport will only be taken where it is kernel-API compatible.

## Recovery package

CI produces one AnyKernel3 ZIP for POCO F1 / Beryllium, intended for TWRP and OrangeFox. The installer prints one SynThink banner and the author line once. The kernel image and Beryllium DTB are packaged together as `Image.gz-dtb`.

## Compatibility target and validation

Target: booting on the user's existing Android ROM/vendor environment that reports Linux 4.9. A successful kernel compile and a valid ZIP are build checks, not proof of device boot or vendor ABI compatibility. Device validation remains a separate required check.
