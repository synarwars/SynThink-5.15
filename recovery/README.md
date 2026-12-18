# SynThink Recovery Installer

The release workflow assembles one AnyKernel3 package for POCO F1 (Beryllium).

- Recovery compatibility target: TWRP and OrangeFox.
- Boot target: `/dev/block/bootdevice/by-name/boot` (A-only Beryllium).
- Payload: `Image.gz-dtb`, made from the built `Image.gz` plus the Beryllium DTB.
- Installer identity: `SynThink`.
- Author line: `by @synarwars`.

The build workflow injects the banner once after AnyKernel3 core initialization. It does not prepend a second banner to the ZIP metadata or duplicate the kernel string.
