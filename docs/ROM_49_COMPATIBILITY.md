# Android ROM Linux 4.9 compatibility plan

## Target definition

SynThink is a Linux 5.15 kernel build intended for the user's existing Android ROM/vendor environment, which currently reports Linux 4.9. The target is not to build a Linux 4.9 kernel. The key compatibility problem is whether a 5.15 kernel can boot the existing ROM ramdisk and work with its vendor userspace, device tree, firmware and proprietary modules.

## Compatibility boundaries

1. **Boot image:** Android boot header version, kernel payload format, ramdisk placement, cmdline, bootconfig and AVB/dm-verity expectations must match the installed boot chain.
2. **Device tree:** Beryllium board ID, panel variant, reserved-memory regions, regulators, GPIOs, clocks, IOMMU/SMMU, USB, storage and thermal zones must match the actual hardware.
3. **Vendor modules:** proprietary modules compiled for a 4.9 kernel are not generally binary-compatible with a 5.15 kernel. Any required module must be rebuilt from source for 5.15 or replaced with a compatible in-tree implementation. Matching a kernel version string does not solve symbol/API/ABI incompatibility.
4. **Userspace interfaces:** Android vendor HALs may depend on legacy kernel interfaces, ioctls, sysfs nodes, binder/ION interfaces, wakelocks, power/thermal controls, camera and display interfaces. These need explicit compatibility checks.
5. **Firmware:** modem, DSP, GPU, camera, touch and other firmware must be sourced from the ROM/device-compatible firmware set and loaded through the expected paths.
6. **SELinux and root:** Magisk and BakaSU need independent runtime validation; kernel configuration success alone does not establish root manager operation.

## Validation gates

- Build gate: full Image, DTB(s), modules and recovery ZIP generated without errors.
- Package gate: inspect boot image format, installer target, device assertion, backup/rollback behavior and ZIP contents.
- Static compatibility gate: compare the actual ROM boot/vendor images, DTB/DTBO, module list, firmware paths, kernel config and required interfaces.
- Device boot gate: cold boot and recovery/rollback tested on the POCO F1.
- Runtime gate: display/touch, audio, camera, modem/Wi-Fi, USB/OTG, charging, thermal throttling, CPU/GPU frequency, suspend/resume, memory pressure and root managers tested.

## Current limitation

The repository currently proves only selected kernel CI build/package runs. It does not contain the actual ROM boot/vendor images or a verified vendor-module compatibility inventory, and it has not been boot-tested on the phone. Therefore 5.15-on-4.9-ROM compatibility remains unproven. Do not claim the ROM is supported until the above gates pass.
