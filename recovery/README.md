# SynThink Recovery Installer

The release workflow produces one AnyKernel3 recovery ZIP for POCO F1 (Beryllium).

## Installer layout

- Recovery target: TWRP / OrangeFox on Beryllium.
- Partition target: A-only `boot`; no writes to `vendor_boot`, `dtbo`, `vendor_dlkm`, `system`, or `system_ext`.
- Installer flow follows the selected Hydra reference: exactly one active `dump_boot;` followed by one active `write_boot;`.
- `do.devicecheck=1`, device names `beryllium` and `Pocophone F1`.
- `do.systemless=1`; `do.modules=0`.
- The package's `Image.gz` payload is the byte-for-byte concatenation of the built gzip kernel and the selected `sdm845-xiaomi-beryllium.dtb`. The DTB is appended to the kernel payload so AnyKernel3 can place both in the boot image.
- The current ROM boot ramdisk is dumped and repacked by AnyKernel3. It is not claimed to remain byte-identical.

## Latest CI status

- Build #53 passed and produced the recovery artifact.
- Build #54 failed in the packaging step because the validator was invoked after changing the working directory into the temporary AnyKernel3 checkout. The validator exists in the repository workspace, not inside that checkout.
- The follow-up commit fixes the invocation to use `$GITHUB_WORKSPACE/scripts/verify_recovery_package.py`. A fresh build must pass before this branch is considered package-test ready.

## Build #53 result

- Commit: `5c3031a40b1e4a6a3d3355d08030b3af2b20b9a3`.
- GitHub Actions build, kernel compilation, DTB validation, recovery ZIP packaging, ZIP integrity check, and artifact upload all succeeded.
- Artifact: `SynThink-5.15-Beryllium-release` (contains the recovery ZIP, kernel output, DTBs, config, Module.symvers, and BakaSU Manager debug APK).
- The recovery ZIP was downloaded and inspected: it contains the AnyKernel3 installer, `Image.gz`, and required tools. Its embedded payload matches the built kernel plus Beryllium DTB exactly.

## Before flashing

CI success is not proof of physical boot or recovery compatibility. The following still require a real Beryllium device and the exact target ROM:

1. Confirm the installed ROM's boot partition and boot-image format are compatible with the AnyKernel3 repack path.
2. Confirm the exact ROM/vendor ABI, firmware, and device-tree requirements.
3. Flash from a supported TWRP or OrangeFox build only after making a boot-image backup and having a tested restore path.
4. Capture recovery logs and the first-boot kernel log (or ramoops/pstore) to verify boot, display, touch, storage, charging, and suspend/resume.
5. Verify BakaSU/Magisk behavior at runtime; inclusion of the BakaSU hook and Manager APK is not proof of root grants.

Do not treat this package as boot-tested. The build has not been flashed or booted on the user's physical device.