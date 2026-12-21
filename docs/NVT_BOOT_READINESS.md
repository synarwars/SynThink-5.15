# NVT boot readiness: remaining evidence

Target: Beryllium, existing System-Ext ROM with 4.9 vendor, 5.15 kernel.
Do not repartition or replace the ROM as a first response to a logo hang.

## Reference findings
- The upstream Beryllium initial DTS report describes a boot to ADB, not a complete Android UI. It also describes a splash framebuffer mapping problem during SMMU initialization. This is a lead, not proof of the same failure in this tree: https://www.mail-archive.com/linux-kernel@vger.kernel.org/msg2288276.html
- The upstream compatible-string correction places the specific panel variant before the generic Beryllium and SoC strings: https://lkml.iu.edu/2604.0/05770.html . Compare against the actual downstream driver bindings; do not apply upstream DTS wholesale.
- The inspected ArrowOS 13 boot image uses a v1 header, 4096-byte pages and appended multiple DTBs; see BOOT_CHAIN_COMPATIBILITY.md. The current single MP v2.1 DTB is not universal.

## Blocking validation
1. Match the actual phone board ID and panel to the selected compiled DTB and compare reserved memory and bootloader handoff against the known-good boot image.
2. Inventory required vendor kernel modules and interfaces; 4.9 binaries cannot be assumed compatible with 5.15. In particular, KGSL and legacy ION userspace compatibility require runtime validation.
3. Verify UFS, first-stage mounts and encryption against the installed ROM's ramdisk and vendor. Preserve its partition map.
4. Keep a known-good boot backup and recovery available. Obtain an early-boot trace from the failing 5.15 kernel; the existing 4.9 dmesg is not that trace.
5. Only after a real boot, validate NVT display/touch, storage, Wi-Fi, audio, camera, charging, suspend/resume and root. CI success alone is not a boot test.

## Current status
The current CI run is building; its result and physical boot are not yet verified. No new hardware fix is established by this audit. See PROJECT_STATUS.md and BOOTLOOP_AUDIT.md for existing work and limitations.
