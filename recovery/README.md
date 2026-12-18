# SynThink Recovery Installer

The release workflow assembles one AnyKernel3 package for POCO F1 (Beryllium).

- Recovery compatibility target: TWRP and OrangeFox (static target; runtime recovery flashing has not been device-tested).
- Boot target: A-only Beryllium `boot` partition.
- Payload: `Image.gz-dtb`, made from the built `Image.gz` plus the selected MP v2.1 Beryllium DTB.
- Installer identity: `SynThink`.
- Author line: `by @synarwars`.

## Build #43 archive inspection

- CI run: https://github.com/synarwars/SynThink-5.15/actions/runs/50362280872
- Artifact: `SynThink-5.15-Beryllium-release`, ID `17257326536`.
- Nested recovery ZIP passed ZIP integrity testing.
- The shipped installer script targets `beryllium`, `BLOCK=boot`, `IS_SLOT_DEVICE=0`, and `do.modules=0`.
- Installer flow follows the user-provided `Hydra-Kernel-OC844.zip`: `dump_boot;` followed by `write_boot;`.
- `KERNEL=Image.gz-dtb` explicitly selects the built kernel payload. The existing ROM ramdisk is extracted and repacked without unrelated device-specific ramdisk edits.
- The shipped script contains no inherited `init.tuna.rc`, `fstab.tuna`, `replace_string init.rc`, or `append_file` example operations.
- The package targets only Beryllium `boot`; no vendor_boot, vendor_dlkm, dtbo, system, or system_ext payload is included.
- This is static archive inspection only. TWRP/OrangeFox install, boot partition detection, rollback, and successful Android boot still require testing on the actual phone.

The build workflow injects the banner once after AnyKernel3 core initialization. It does not prepend a second banner or duplicate the kernel string.
