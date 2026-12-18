# SynThink-5.15 project status

Updated: 2026-12-19
Priority: NVT/Tianma boot path first; FTS/EBBG excluded from the initial boot target.
Target device: Xiaomi POCO F1 (Beryllium / Snapdragon 845)
Target environment: user's existing Android ROM/vendor stack reporting Linux 4.9
Kernel branch: `main`

## Latest CI verification

- Build #40 (run `50351274337`, commit `4b76a950174d39ae5d35bb080cc1efed21fbb8b0`): **SUCCESS**. Kernel compile, DTB/modules build, output checks, BakaSU Manager collection, single AnyKernel3 recovery ZIP packaging, ZIP integrity validation, and artifact upload all completed successfully.
- Build #40 artifact: `SynThink-5.15-Beryllium-release`, artifact ID `17252502924`, size 101,010,435 bytes, SHA-256 `c8d4bc4bccf6ef4c1a9e4b891923092e361a65d0d27a87e9b35cf245983c22ee`, expires 2027-01-17.
- Build #42 (run `50357955287`, commit `79eadd4979737d3c5ebc4a679fe1f88cf4c1e240` on `main`): **SUCCESS**. The job completed kernel build, output checks, BakaSU Manager download, recovery ZIP packaging, ZIP integrity checks, and artifact upload. This run predates the `audit/nvt-dt-schema` branch changes, so it does not validate the compiled-FDT validator or the branch-only packaging changes. No physical boot evidence exists.
- NVT schema alignment, exact I2C/IRQ/reset wiring assertions, and AnyKernel ramdisk-sanitization are included in this revision. The next CI run must validate the combined changes.
- **Do not flash Build #40's artifact.** Inspection of the nested recovery ZIP found that upstream AnyKernel3 template still contained unrelated example edits to `init.rc`, `init.tuna.rc`, and `fstab.tuna`. The staged workflow removes those edits and verifies the final ZIP installer script; a fresh build is required before any recovery package can be considered for further review. Build #41 uses the same pre-sanitization workflow and must also be treated as non-flashable if it uploads an artifact.
- Build success validates compilation and packaging only. It does **not** prove that the kernel boots on hardware or that proprietary modules from the user's Linux 4.9 ROM are compatible.

## NVT-first corrective change

- Found a regulator supply-name mismatch: the Tianma panel driver requests `vddio`, while the Beryllium DTS previously declared `vddi0` (zero instead of letter `o`). This could make panel probe fail when requesting its required regulator.
- Corrected the DTS property to `vddio-supply` and added CI assertions for the Tianma compatible plus `vddio`, `vddpos`, and `vddneg` supplies; the misspelled property is explicitly rejected.
- A second binding audit found the NVT reset line used singular `reset-gpio`, while `nt36xxx.c` requests the standard descriptor name `reset` (DT property `reset-gpios`). Corrected it to `reset-gpios = <&tlmm 32 GPIO_ACTIVE_HIGH>` and added CI checks that reject the singular spelling. Hardware polarity and runtime behavior still require device validation.
- Corrected the device-tree schemas to match the actual NVT/Tianma implementation: the panel driver matches the single compatible `tianma,fhd-video`, the required supply is `vddio-supply` (not the old typo `vddi0-supply`), and its reset GPIO polarity is documented as active-low to match the DTS. The NT36xxx touchscreen schema now accepts both `novatek,nt36525` and `novatek,nt36672a`, with its example aligned to the Beryllium NVT node.
- CI now asserts the panel/touch binding contract and rejects the stale supply typo. This is schema/source consistency validation; full `dtbs_check` and device runtime validation remain outstanding.
- Added `scripts/verify_beryllium_nvt_dtb.py` to parse the compiled FDT and verify MP v2.1 board/MSM identity, NVT I2C address/IRQ/reset GPIO, Tianma panel supplies, and panel reset GPIO. This checks the compiled DTB rather than relying only on source grep; it intentionally validates the current single MP v2.1 target, not all five Beryllium revisions.
- This is a source-level correction, not proof of panel illumination or successful Android boot. Build and hardware validation are still required.

## Implemented / present in source

- Linux 5.15 arm64 kernel tree and Beryllium target config.
- ZyC Clang 15.0.7-20260801 download with SHA-256 verification.
- ThinLTO enabled; FullLTO explicitly disabled.
- BakaSU Manual Hook integration pinned to commit `8b98ae9133db451b18069e162fd888742f7d2dd3`; CI detects BakaSU v4.2.0-rc3 and Manual Hook. Runtime root grant/manager operation remains untested on device.
- Native kernel LZ4 compression, HC compression, and decompression Kconfig enabled.
- EROFS in-place decompression margin guard.
- Novatek NT36xxx touchscreen driver and Tianma/NVT DT compatible.
- EDT FocalTech driver has generic FT5452 and FT8719 compatible entries/contact-count data; this is not the vendor FTS driver or firmware upgrade implementation.
- CI packages one AnyKernel3 ZIP and validates its archive integrity.
- BakaSU manager debug APK is included in the CI artifact.

## Not complete / must not be advertised as complete

### Boot and ROM compatibility
- No physical-device boot validation or sustained boot/stress test has been recorded.
- Linux 5.15 to Linux 4.9 vendor compatibility remains unproven. Required checks include DT/DTB matching, vendor module ABI/symbol dependencies, initramfs/ramdisk expectations, boot image header/layout, firmware loading, SELinux/init interfaces, and critical peripheral bring-up.
- The current workflow builds kernel modules and checks `Module.symvers`, but it does not prove compatibility with proprietary modules from the user's ROM.
- The recovery ZIP is not a safe-to-flash guarantee. Do not flash to the only boot slot or without a known-good boot image/recovery restore path.

### Touchscreen and display variants
- NVT/Tianma: the current DTS selects Tianma video panel and Novatek NT36672A at I2C address 0x62; driver/config compile checks pass. Runtime touch, suspend/resume, wake IRQ, DT2W/DT2S, and panel behavior have not been device-tested.
- FTS/EBBG: no complete vendor FocalTech driver integration for Beryllium EBBG has been verified. Generic EDT FT5452/FT8719 protocol entries are not equivalent to the SynThinkV1-5.4 vendor driver.
- Safe FT5452/FT8719 chip/project detection and firmware upgrade dispatch: NOT DONE.
- Firmware/pramboot provenance and hardware/project allowlist validation: NOT DONE. Automatic firmware flashing must remain disabled until verified.
- Independent EBBG panel driver/DTB, power/DSI sequence, and package selector: NOT DONE.
- Independent DT2W and DT2S for NVT and FTS, including IRQ wake and suspend/resume validation: NOT DONE.
- FT5452 must not be bound to Beryllium EBBG without verified hardware identity.

### Root and kernel subsystems
- The previous artifact audit found `qcom-spmi-haptics.ko` was the sole generated module, while the recovery installer does not install modules. The Beryllium fragment now builds `INPUT_QCOM_SPMI_HAPTICS` into the kernel and CI requires an empty `modules.order`, avoiding an orphan module and avoiding reliance on incompatible 4.9 vendor-module ABI.
- BakaSU Manual Hook: CI integration and build checks passed; runtime root grant/manager operation is NOT device-tested.
- Magisk compatibility: NOT device-tested.
- CPU/GPU, memory, thermal, camera, USB/data transfer/charging, and stutter behavior: require subsystem-specific audit, compile/runtime checks, and device tests before completion.
- Current recovery ZIP packages only the configured Tianma/NVT Beryllium DTB as `Image.gz-dtb`; it is not a dual-panel selector.

### Compression
- Upstream LZ4 v1.11.1 kernel port: NOT DONE. Existing kernel LZ4 Kconfig and EROFS margin guard do not mean upstream v1.11.1 is installed. See `LZ4_1.11.1_PORTING_AUDIT.md`.

## Next integrated work phases

1. Complete the upstream LZ4 v1.11.1 kernel port and all caller/preboot/workspace migrations; add regression tests.
2. Port the FTS vendor driver with verified chip/project detection and firmware allowlisting; keep firmware auto-flash disabled until proven.
3. Add and validate EBBG panel/DTB separately from Tianma/NVT; implement independent DT2W/DT2S and wake handling per variant.
4. Audit vendor module ABI and boot image/ramdisk compatibility against the actual target ROM.
5. Audit BakaSU and Magisk runtime behavior, then CPU/GPU, memory, thermal, camera, USB/charging, and stutter subsystems.
6. Add a dual-variant recovery selector only after both complete hardware paths are independently built and validated.
7. Perform controlled device boot and sustained runtime testing with a known-good restore path; only then mark boot compatibility as validated.

## Reporting rule

Track each feature separately as: source present, config enabled, CI compiled, packaged, device tested. These states are not interchangeable.
