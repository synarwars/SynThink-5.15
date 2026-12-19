# SynThink Recovery Installer

The release workflow produces one AnyKernel3 recovery ZIP for POCO F1 (Beryllium).

## Installer layout

- Recovery target: TWRP / OrangeFox on Beryllium.
- Partition target: A-only `boot`; no writes to `vendor_boot`, `dtbo`, `vendor_dlkm`, `system`, or `system_ext`.
- Installer flow follows the selected Hydra reference: exactly one active `dump_boot;` followed by one active `write_boot;`.
- `do.devicecheck=1`, device names `beryllium` and `Pocophone F1`.
- `do.systemless=1`; `do.modules=0`.
- Payload name: `Image.gz-dtb`, formed from the built gzip kernel followed by the selected compiled Beryllium DTB.
- The current ROM boot ramdisk is dumped and repacked by AnyKernel3. It is not claimed to remain byte-identical.

## Latest CI status

- Build #61 completed successfully on commit `9ea5550191897426ea755a22229a85e526c375d8`.
- Kernel build, DTB build/static checks, BakaSU integration/config checks, recovery ZIP packaging, ZIP integrity, exact `Image.gz-dtb` payload comparison and artifact upload all passed.
- [Build #61 workflow](https://github.com/synarwars/SynThink-5.15/actions/runs/50416216236).
- Artifact: `SynThink-5.15-Beryllium-release`.

CI success means build/package checks passed. It does not prove physical boot, display/touch/GPU operation, vendor ABI compatibility, or root grants.

## ROM compatibility baseline

The ROM-side boot image facts are already extracted and documented in [BOOT_CHAIN_COMPATIBILITY.md](../docs/BOOT_CHAIN_COMPATIBILITY.md), with the consolidated work ledger in [PORTING_STATUS.md](../docs/PORTING_STATUS.md).

The inspected ROM boot image is Android boot image v1, 4096-byte page size, gzip kernel, approximately 1.36 MB ramdisk and appended Qualcomm DTB tail. The current 5.15 package still carries only the MP v2.1 DTB; it is not yet universal across all five Beryllium board revisions recorded in the ROM audit.

## Before flashing

The following still require the actual Beryllium device and exact target ROM:

1. Confirm board revision and DTB selection; do not flash the MP v2.1-only payload to another board revision.
2. Confirm the AnyKernel3-repacked boot image header, ramdisk, cmdline, DTB handoff and AVB behavior.
3. Keep a known-good boot image and tested restore path.
4. Verify boot-to-Android and capture 5.15 pstore/serial logs if it restarts.
5. Test display, touch, GPU, UFS/encryption, charging, Wi-Fi, audio, camera, sensors and suspend/resume.
6. Verify BakaSU/Magisk runtime behavior; inclusion of the kernel hook and Manager APK is not proof of root grants.

Do not describe this package as boot-tested until the physical POCO F1 reaches Android userspace.
