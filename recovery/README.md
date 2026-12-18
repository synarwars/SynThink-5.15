# SynThink Recovery Installer

The release workflow assembles one AnyKernel3 package for POCO F1 (Beryllium).

## Selected installer reference

The user selected the supplied `Hydra-Kernel-OC844.zip` as the first installer reference. The SynThink branch `recovery/hydra-dump-write` therefore configures:

- Recovery target: Beryllium, intended for TWRP and OrangeFox.
- Boot target: A-only `/dev/block/bootdevice/by-name/boot`.
- AnyKernel3 flow: `dump_boot;` followed by `write_boot;`.
- `do.systemless=1`, matching the supplied Hydra installer.
- `do.modules=0`; no separate kernel modules are installed.
- Kernel payload: `Image.gz-dtb`, assembled from the built `Image.gz` and the selected MP v2.1 Beryllium DTB.
- Device check enabled for `beryllium` / `Pocophone F1`.
- No device-specific ramdisk edits such as `init.tuna.rc`, `fstab.tuna`, `replace_string init.rc`, or `append_file`.

The explicit `KERNEL=Image.gz-dtb` selection is retained so the installer does not depend on AnyKernel3's default kernel filename detection. The existing ROM ramdisk is extracted and repacked by the Hydra-style flow; it is not claimed to remain byte-identical.

## Validation status

- Build #47 compiled the kernel, DTBs, and modules successfully and passed the DTB/output checks.
- Build #47 failed in the recovery packaging step because the runner's Git connection reset while cloning AnyKernel3. No release artifact was uploaded by that run.
- The Hydra-style installer change is on branch `recovery/hydra-dump-write`; it has not yet completed a successful CI package build.
- A retry loop was added around the AnyKernel3 clone to address transient network failures.
- ZIP integrity, embedded script assertions, recovery installation, and Android boot must be verified on the branch build before calling the package ready for boot testing.

## Scope and safety

The package is intended to write only the Beryllium `boot` partition. It does not package `vendor_boot`, `vendor_dlkm`, `dtbo`, `system`, or `system_ext` images. Static script checks do not prove correct boot partition detection or safe flashing on every recovery build.

TWRP/OrangeFox installation, boot-image repacking on the actual ROM, rollback behavior, and successful Android boot remain untested on the physical device.
