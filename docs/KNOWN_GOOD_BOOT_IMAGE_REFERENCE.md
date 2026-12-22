# Known-good Beryllium boot image reference

Status: reference recorded; binary payload is not present in this repository yet.

## User-provided reference

- Filename supplied by the user: `boot-known-good.img`
- Device: Xiaomi POCO F1 / Beryllium
- Known-good running kernel reported with this reference: `4.9.337-Chimera-V4`
- Intended role: recovery/known-good boot image that reaches the Android homescreen.
- Target under investigation: SynThink 5.15. Do not confuse the 4.9 recovery kernel with the 5.15 target.

## Required use in the 5.15 bring-up

Treat this image as the baseline for a binary comparison against the ROM's installed boot image and SynThink 5.15 packaging. Inspect, at minimum:

1. Android boot image header version, page size, kernel/ramdisk/second/recovery-DTBO sizes and load addresses.
2. Kernel compression and payload boundaries.
3. DTB/DTBO placement and format.
4. Ramdisk contents, fstab, init rc files, and bootconfig/cmdline.
5. Boot image checksum and exact source provenance.

Do not infer these values from the filename or from the running 4.9 kernel's `/proc/cmdline`.

## Binary availability

The original upload was present in the earlier conversation, but its binary bytes are not currently exposed to the repository-writing session. The GitHub file-writing integration available here accepts UTF-8 text only; it cannot commit an opaque `.img` binary. Therefore this document records the reference and the required comparison, but **does not claim that `boot-known-good.img` itself has been committed**.

When the original binary is attached in an accessible session, add it under `reference/boot-known-good.img` (or store it as a versioned release asset if repository size policy requires), calculate SHA-256, and update this document with the exact hash and size. Do not substitute a newly generated image or a guessed file.
