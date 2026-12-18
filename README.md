# SynThink

Linux 5.15 kernel for Xiaomi POCO F1 (Beryllium / SDM845).

## Source baseline

- Repository: https://github.com/pundiramit/linux
- Branch: `beryllium-android-5.15`
- Pinned commit: `4eaf18d718c10712d1b70dc6f7b0faac5005a3ac`

The repository contains the complete Linux kernel source tree in its standard layout. Device configuration and recovery packaging are maintained alongside it.

## Build

The CI build uses the requested command interface:

```sh
make O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 gki_defconfig
scripts/kconfig/merge_config.sh -m -O out out/.config arch/arm64/configs/beryllium_gki.fragment
make O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 olddefconfig
make O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 -j"$(nproc --all)" Image.gz dtbs modules
```

ThinLTO is required:

```config
CONFIG_LTO=y
CONFIG_LTO_CLANG=y
CONFIG_LTO_CLANG_THIN=y
```

## Toolchain selection

The ZyCromerZ/Clang release list currently does not expose a ZyC Clang 19 release asset. To avoid inventing a release or using an unverified archive, this build is pinned to the verified ZyC Clang **16.0.6-20260807** release:

- Release: https://github.com/ZyCromerZ/Clang/releases/tag/16.0.6-20260807-release
- Archive: `Clang-16.0.6-20260807.tar.gz`
- SHA-256: `c11341a58e15cebc4e25472291791ae6a5dceb3675c9dfde2cb035ad893b6ae0`
- LLVM commit: `7cbf1a2591520c2491aa35339f227775f4d3adf6`

This is a conservative, known ZyC release choice for the 5.15 build; the CI verifies the archive hash before compiling.

## Kernel identity and recovery installer

- Kernel name: `SynThink`
- Recovery author line: `by @synarwars`
- One installer banner only; title is not repeated.
- CI packages an AnyKernel3 recovery ZIP for POCO F1 / Beryllium and uploads it with the raw build outputs.

## LZ4 and BakaSU

- LZ4 reference requested: https://github.com/lz4/lz4/releases/tag/v1.10.0
- BakaSU source: https://github.com/Baka-SU/BakaSU
- BakaSU Manager debug APK: https://nightly.link/Baka-SU/BakaSU/workflows/build-manager/main/Manager-debug.zip

The kernel currently has the Linux-kernel-adapted LZ4 implementation under `lib/lz4`; upstream userspace LZ4 must not be copied over it blindly. BakaSU's manager APK is a userspace app, while kernel root support requires the BakaSU kernel component and its manual-hook integration. These remain explicit integration/validation tasks rather than being represented as completed.

## Compatibility target

Target: POCO F1 / Beryllium / Snapdragon 845, intended for the user's existing Android ROM/vendor environment that reports Linux 4.9. Successful compilation and ZIP creation do not prove device boot or vendor ABI compatibility; device testing remains required.
