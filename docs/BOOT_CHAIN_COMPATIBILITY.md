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

- CI builds a gzip kernel and one compiled Beryllium DTB.
- The recovery ZIP contains `Image.gz-dtb`, formed as exact bytes: built `Image.gz` followed by the selected DTB.
- AnyKernel3 uses `dump_boot;` then `write_boot;` and targets the A-only `boot` partition.
- The installer dumps and repacks the installed ROM boot image. It does not ship a replacement ROM ramdisk or write vendor_boot, dtbo, vendor, system or system_ext.
- CI validator verifies ZIP integrity, exact kernel+DTB concatenation, Beryllium device checks and boot-only installer commands.

Important limitation: the current selected DTS uses board-id 69 / msm-id 321:0x20001 (MP v2.1). The ROM boot image contains five Beryllium board variants. A single MP v2.1 DTB cannot be claimed universal for P0/P1/P2 revisions. The current package must be treated as MP v2.1-scoped until multi-DTB selection is implemented and validated.

## Boot-chain risks still open

1. **Bootloader DTB selection:** the existing ROM uses an appended Qualcomm DTB table. The current package concatenates one DTB to the kernel; the bootloader/AnyKernel3 repack behavior must be confirmed against the exact device board revision and bootloader expectations.
2. **Ramdisk preservation:** AnyKernel3 dumps and repacks the current ROM boot image; it is not byte-identical preservation. Confirm the repacked header, ramdisk compression, cmdline, page size, kernel offset, tags offset and DTB handoff on the actual ROM.
3. **AVB/vbmeta:** the ROM includes AVB0 vbmeta. The current installer has automatic vbmeta handling disabled/neutralized by its chosen script. Do not assume AVB behavior is harmless; verify the target ROM's boot verification state and recovery procedure.
4. **Vendor ABI:** Linux 4.9 vendor modules cannot be assumed loadable on Linux 5.15. Required functions must be built into 5.15 or ported with compatible interfaces.
5. **First-stage mounts and encryption:** the 5.15 kernel must retain UFS, filesystem, inline crypto/ICE and Android interfaces expected by the existing ramdisk.
6. **MP v2.1 panel:** the base DTS now selects the GVO RM69299 command panel, matching the supplied ArrowOS MP v2.1 DTB. Its dedicated driver uses the donor GVO init sequence and panel timing; VDDIO uses PM8998 L14, VCI uses the GPIO35 fixed regulator, and the DSI host receives TE GPIO10. Display, TE, brightness and rail behavior still require device validation.
7. **Board-specific reserved memory:** the current MP v2.1 DTS mirrors ArrowOS's `0xaf000000` / 16 MiB ramdump framebuffer reservation and the adjacent `0xb0000000` / 4 MiB ramoops reservation. CI checks both ranges and rejects overlaps. This does not yet prove pstore persistence after a failed 5.15 boot.

## Validation status

| Check | Status |
|---|---|
| ROM boot image header/ramdisk/fstab/AVB baseline extracted | DONE in SynThink-5.10 |
| Current CI kernel+DTB ZIP integrity and payload checks | PASS in build #61 |
| Current installer boot-only static checks | PASS in build #61 |
| All five ROM Beryllium DTB variants supported by 5.15 | NOT DONE |
| Repacked boot image header/ramdisk/cmdline verified on target ROM | NOT DONE |
| AVB behavior verified on target device | NOT DONE |
| Physical boot to Android userspace | NOT TESTED |
| Physical first-stage mounts, encryption and vendor services | NOT TESTED |

## Next action without repeating ROM extraction

Use the already extracted ROM facts as fixed test inputs. The next code work is to implement a board-revision-aware DTB strategy and add reproducible boot-image metadata checks to CI. Only after the selected board DTB and AnyKernel3 repack path are proven should the package be described as ready for device boot testing.
