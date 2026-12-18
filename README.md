# SynThink

Linux 5.15 kernel for Xiaomi POCO F1 (Beryllium / SDM845).

This repository is being rebuilt from a clean, device-oriented Linux source baseline.

## Source baseline

- Repository: https://github.com/pundiramit/linux
- Branch: `beryllium-android-5.15`
- Pinned commit: `4eaf18d718c10712d1b70dc6f7b0faac5005a3ac`

The full upstream kernel source tree is imported without flattening or renaming its standard Linux directories. SynThink-specific configuration, build helpers, and recovery packaging are kept in their conventional locations.

## Build interface

The intended build interface is:

```sh
make O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 <beryllium_defconfig>
make O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 -j"$(nproc --all)"
```

The exact Beryllium defconfig target and toolchain pin are finalized against the imported source before release builds are enabled.

## Device compatibility

Target: POCO F1 / Beryllium / Snapdragon 845.

The kernel is intended for the existing Android ROM/vendor environment that reports Linux 4.9. A successful compile is not proof of vendor ABI compatibility or device boot. DTB, vendor interfaces, modules, firmware, and device testing remain separate validation gates.

## Branding

- Kernel name: `SynThink`
- Recovery banner: one large `SynThink` title with a lamp-bulb dot over the `i`, followed by `by @synarwars`.
- The banner is rendered once by the installer; no duplicated title block.

## Requested components

- ThinLTO: `CONFIG_LTO=y`, `CONFIG_LTO_CLANG=y`, `CONFIG_LTO_CLANG_THIN=y` where supported by this source/config.
- LZ4 upstream reference: https://github.com/lz4/lz4/releases/tag/v1.10.0
- BakaSU source: https://github.com/Baka-SU/BakaSU
- BakaSU Manager debug workflow: https://nightly.link/Baka-SU/BakaSU/workflows/build-manager/main/Manager-debug.zip

The Manager APK is a userspace application; it is not a substitute for the kernel-side BakaSU integration and manual-hook call sites.
