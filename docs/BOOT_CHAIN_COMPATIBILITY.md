# Beryllium ROM boot-chain compatibility baseline

Target: SynThink Linux 5.15 on the existing POCO F1 / Beryllium Android ROM whose embedded vendor kernel is Linux 4.9.337.

This document reuses the ROM extraction already recorded in SynThink-5.10. It is not a request to upload or manually replace the ROM's boot.img.

## Known-good ROM boot image facts

Source evidence: SynThink-5.10 `docs/ARROWOS13_ROM_COMPATIBILITY.md`, ROM archive `source-romarrow13.zip`.

- Android boot image header: v1.
- Page size: 4096 bytes.
- Kernel payload: gzip-compressed.
- Ramdisk: approximately 1.36 MB.
- Qualcomm DTB data: appended DTB tail (17 DTBs in the inspected boot image).
- Embedded kernel release: `4.9.337-Etude-Op.13-No.2-g7c7048d2`.
- Boot command line identifies the UFS boot device `soc/1d84000.ufshc`.
- `vbmeta.img` has AVB0 magic.
- No standalone `dtbo.img` or `vendor_boot.img` was present in the inspected ROM ZIP.
- Ramdisk `fstab.qcom`: system, system_ext and vendor first-stage EXT4 mounts; userdata EXT4/F2FS alternatives with ICE file encryption.

These are ROM-side facts. They do not establish that the current 5.15 kernel is ABI-compatible with the 4.9 vendor userspace.

## Current SynThink 5.15 recovery path

- CI builds a gzip kernel and all five compiled Beryllium board-matrix DTBs.
- The recovery ZIP contains `Image.gz-dtb`, formed as exact bytes: built `Image.gz` followed by five raw FDT blobs in the verified board-matrix order. `scripts/verify_recovery_package.py` checks the exact concatenated payload and all five identities.
- AnyKernel3 uses `dump_boot;` then `write_boot;` and targets the A-only `boot` partition.
- The installer dumps and repacks the installed ROM boot image. It does not ship a replacement ROM ramdisk or write vendor_boot, dtbo, vendor, system or system_ext.
- CI validator verifies ZIP integrity, exact kernel+DTB concatenation, Beryllium device checks and boot-only installer commands.

Current source/build state: the package carries five FDTs in the recorded board matrix (P0 v2, P0 v2.1, P1 v2.1, P2 v2.1 and MP v2.1), rather than only the MP v2.1 DTB. The five wrappers still share the current main hardware DTS baseline; inclusion of five board IDs does not prove that revision-specific electrical differences are fully ported or that bootloader selection works on hardware. Treat this as multi-ID packaging/static validation, not universal hardware support.

## Boot-chain risks still open

1. **Bootloader DTB selection:** the existing ROM uses an appended Qualcomm DTB tail. The current package appends five raw FDTs after the gzip kernel and statically checks their identities/order. Actual bootloader selection and handoff still require confirmation on the target board revision.
2. **Ramdisk preservation:** AnyKernel3 dumps and repacks the current ROM boot image; it is not byte-identical preservation. Confirm the repacked header, ramdisk compression, cmdline, page size, kernel offset, tags offset and DTB handoff on the actual ROM.
3. **AVB/vbmeta:** the ROM includes AVB0 vbmeta. The current installer has automatic vbmeta handling disabled/neutralized by its chosen script. Do not assume AVB behavior is harmless; verify the target ROM's boot verification state and recovery procedure.
4. **Vendor ABI:** Linux 4.9 vendor modules cannot be assumed loadable on Linux 5.15. Required functions must be built into 5.15 or ported with compatible interfaces.
5. **First-stage mounts and encryption:** the inspected ROM `fstab.qcom` uses first-stage EXT4 mounts for `system`, `system_ext` and `vendor`, with EXT4/F2FS alternatives for encrypted userdata using ICE. The available ROM extraction does not establish super-backed logical partitions; do not infer dynamic partitions from Device Mapper support. The 5.15 kernel must retain UFS, filesystem, inline crypto/ICE and Android interfaces expected by that ramdisk.
6. **MP v2.1 panel baseline:** the current base DTS selects Tianma NT36672A video mode (`tianma,fhd-video`) with VDDIO from PM8998 L14 and positive/negative bias from LAB/IBB. The EBBG FT8719 panel remains a separate experimental overlay. Panel selection and rails are static-source checks only; real display, touch, brightness and power behavior still require device validation.
7. **Board-specific reserved memory:** the current MP v2.1 DTS mirrors ArrowOS's `0xaf000000` / 16 MiB ramdump framebuffer reservation and the adjacent `0xb0000000` / 4 MiB ramoops reservation. CI checks both ranges and rejects overlaps. This does not yet prove pstore persistence after a failed 5.15 boot.

## Validation status

| Check | Status |
|---|---|
| ROM boot image header/ramdisk/fstab/AVB baseline extracted | DONE in SynThink-5.10 |
| Current CI kernel+DTB ZIP integrity and payload checks | PASS in build #61 |
| Current installer boot-only static checks | PASS in build #61 |
| Five Beryllium board-ID FDTs included and statically checked in package | SOURCE/PACKAGE CHECKED; revision-specific hardware behavior NOT VALIDATED |
| Repacked boot image header/ramdisk/cmdline verified on target ROM | NOT DONE |
| AVB behavior verified on target device | NOT DONE |
| Physical boot to Android userspace | NOT TESTED |
| Physical first-stage mounts, encryption and vendor services | NOT TESTED |

## Next action without repeating ROM extraction

Use the already extracted ROM facts as fixed test inputs. The next code work is to verify the bootloader's actual DTB matching behavior against the five-entry payload, capture the repacked boot image metadata, and close UFS/first-stage mount evidence. Only after the AnyKernel3 repack path and board-specific handoff are proven should the package be described as ready for device boot testing.
