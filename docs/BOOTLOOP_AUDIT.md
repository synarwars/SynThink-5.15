# SynThink 5.15 Beryllium boot-loop audit

## Evidence received

The supplied `dmesg.log` identifies itself as Linux `4.9.230~SilverCore-v6.0-g7e9da31cc7a7-dirty`. It is a log from the existing 4.9 environment, not a captured trace from the failing SynThink 5.15 boot.

The 4.9 log records Novatek NT36672A using GPIO31 for its interrupt. It also records an unrelated FocalTech FT5x06 probe failing because GPIO31 is already requested. This is a real GPIO ownership conflict in the supplied 4.9 log, but it is not proven to be the cause of the 5.15 boot loop.

The supplied `recovery.log` confirms Beryllium and identifies the boot partition as `/dev/block/sde45` (64 MiB). It is recovery metadata, not the failing kernel's early-boot trace.

## Changes in this audit commit

1. Disable the unrelated FocalTech FT5x06 driver in the 5.15 Beryllium config; keep Novatek NT36XXX enabled.
2. Enable built-in pstore, pstore console, and ramoops backend support for future diagnostics.
3. Do not invent a ramoops physical address. A reserved-memory node must be based on a verified Beryllium memory map before persistent logging can be guaranteed.
4. Package the gzip kernel followed by the compiled Beryllium DTB as `Image.gz-dtb`, matching the user's familiar AnyKernel3 layout. CI checks the exact concatenated bytes and rejects a parallel `Image.gz` member.
5. Keep the boot-only Hydra/AnyKernel3 install flow and shell syntax validation.

## Remaining blockers / unverified areas

- No pstore record was supplied from the 5.15 boot attempt. The uploaded dmesg is Linux 4.9.230.
- KGSL Adreno 630 is not yet ported into this 5.15 tree. DRM MSM is not an equivalent replacement for Android's KGSL userspace interface. This remains a graphics/userspace compatibility gap; it is not proven to be the cause of the early boot loop.
- The 4.9 vendor module ABI is not guaranteed to match a 5.15 kernel. Required vendor-facing drivers must be built in or ported for this kernel; the recovery installer currently does not install external kernel modules.
- Tianma/NVT DTB checks are static checks only. They do not prove panel timing, touch IRQ behavior, reset polarity, or runtime display initialization on the device.
- No physical boot-to-homescreen, suspend/resume, Wi-Fi, audio, camera, sensor, charging, or root runtime test has passed yet.

## Next validation

Build the revised ZIP, inspect the generated `Image.gz-dtb` member and installer, then test on-device with the known-good kernel kept available as a recovery path. If it reboots, collect pstore only after confirming that the ramoops reserved-memory region is present and preserved.
