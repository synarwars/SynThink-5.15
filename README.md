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

Build target: `gki_defconfig`, merged with `arch/arm64/configs/beryllium_gki.fragment`, then `olddefconfig`. This is the device-oriented config path present in the imported source; it is not a standalone `beryllium_defconfig`.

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

The Manager APK is a userspace application; it is not a substitute for the kernel-side BakaSU integration and manual-hook call sites.\n\n## Pinned compiler\n\n- ZyC Clang release: `15.0.7-20260801-release`\n- Archive: `Clang-15.0.7-20260801.tar.gz`\n- SHA-256: `f47fea846f9acbea579f27407355fc769d34fa197fff9bab5da75982e9dbe7fa`\n- LLVM project commit: `8dfdcc7b7bf66834a761bd8de445840ef68e4d1a`\n\nThe GitHub Actions build downloads this exact release and verifies its SHA-256 before compiling. Build output is retained as a workflow artifact; successful compilation does not establish device boot compatibility.\n
