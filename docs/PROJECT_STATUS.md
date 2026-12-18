# SynThink-5.15 project status

Updated: 2026-12-19  
Priority: NVT/Tianma boot path first; FTS/EBBG excluded from the initial boot target.  
Target device: Xiaomi POCO F1 (Beryllium / Snapdragon 845)  
Target environment: user's existing Android ROM/vendor stack reporting Linux 4.9  
Integrated baseline: `main` (current donor audit recorded in this documentation update)

## Latest CI verification

- Build #43 (run `50362280872`, commit `178ca3cbfae9620f687ebc88aa7a882f17a75c3f`, branch `audit/nvt-dt-schema`): **SUCCESS**. All 13 workflow steps passed, including ZyC Clang checksum, BakaSU Manual Hook setup, config assertions, LZ4/EROFS guard checks, kernel + DTB + modules build, compiled-FDT NVT/Tianma validation, output checks, BakaSU Manager collection, single AnyKernel3 recovery ZIP packaging, ZIP integrity/sanitizer checks, and artifact upload.
- Build #43 artifact: `SynThink-5.15-Beryllium-release`, artifact ID `17257326536`, size 101,011,920 bytes, SHA-256 `e60c5f986edb759a79aaee8ded3c48fb6aa347bd4a8fc05bd6aa3e950d363cf1`, expires 2027-01-17.
- Artifact was downloaded and inspected: outer Actions ZIP contains `Image.gz`, Beryllium MP v2.1 DTB, `Module.symvers`, empty `modules.order`, `.config`, BakaSU Manager debug APK, and nested `SynThink-5.15-Beryllium.zip`.
- Nested recovery ZIP passed archive integrity inspection. It contains `Image.gz`, `Image.gz-dtb`, AnyKernel3 core, and installer. Installer is configured for Beryllium / A-only `boot`, uses `split_boot` + `flash_boot`, and the exact shipped script has no inherited `init.tuna.rc`, `fstab.tuna`, `replace_string init.rc`, or `append_file` operations.
- Build #42 on `main` (run `50357955287`, commit `79eadd4979737d3c5ebc4a679fe1f88cf4c1e240`): **SUCCESS**, but predates the audit-branch FDT validator and installer sanitation.
- Build #40's old artifact remains diagnostic only and must not be flashed; its nested installer contained unrelated template ramdisk modifications.
- Build success and archive inspection prove compilation/packaging properties only. They do **not** prove successful boot, panel illumination, touch operation, or vendor ABI compatibility on the phone.

## Boot-tested SynThinkV1-5.4 donor findings

- Primary donor is the user's synarwars/SynThinkV1-5.4 repository, main at c4dbc6cb205c12497d8c9810641ff560d6785fe2 (Linux 5.4.302). The user identifies this exact project as physically boot-tested on their Beryllium device; this is user-reported device evidence, distinct from GitHub CI evidence.
- The 5.4 build script defaults to VARIANT=se; patches/fstab/fstab-default.patch maps Android system_ext to the cust block partition, alongside system and vendor. This is the known-good System-Ext layout reference. Verify the target ROM's actual fstab/by-name map before porting; do not assume every System-Ext ROM maps identically.
- Its Beryllium DTS selects dsi_tianma_fhd_nt36672a_video as the default DSI panel and also carries a separate dsi_ebbg_fhd_ft8719_video panel node.
- Its Beryllium P0 DTS contains vendor Novatek novatek@62 and FocalTech focaltech@38 nodes. The source comment explicitly documents NVT-before-FTS probe order because a failed NVT ID probe releases shared GPIOs for FTS. Preserve this ownership logic when porting.
- The 5.4 board config enables both CONFIG_TOUCHSCREEN_NT36XXX_MI845=y and CONFIG_TOUCHSCREEN_FTS_MI=y.
- CI evidence: SynThinkV1-5.4 Build #25 succeeded (run 50357417945, commit 865143d11299a74728bc1ce540824ad506f8ec5a) and uploaded flashable ZIP artifact 17255401793. This proves compilation and ZIP checks; the physical boot status is based on the user's report.
- The 5.4 workflow builds host-side LZ4 v1.11.1 for tooling; that does not establish that the kernel's in-kernel LZ4 implementation is upstream v1.11.1. The 5.4 defconfig explicitly uses CONFIG_LTO_NONE=y, so it is a hardware/source donor, not a configuration to copy wholesale into 5.15.

## System-Ext target layout

- Target ROM is confirmed by the user to use a System-Ext partition layout.
- The SynThinkV1-5.4 donor's default System-Ext fstab maps system_ext to cust. SynThink-5.15 must preserve the ROM's actual partition mapping rather than assume a generic system_ext block name.
- The kernel installer writes only the Beryllium A-only boot partition. It must not write to system_ext or cust.

## NVT-first corrective changes

- Corrected Tianma panel supply typo from `vddi0-supply` to `vddio-supply`, matching the panel driver's regulator name.
- Corrected NVT reset property from singular `reset-gpio` to `reset-gpios`, matching `devm_gpiod_get_optional(..., "reset", ...)`.
- Aligned panel and touchscreen DeviceTree schemas with the actual driver OF matches and Beryllium DTS.
- Added `scripts/verify_beryllium_nvt_dtb.py` to parse the compiled FDT and check MP v2.1 board/MSM identity, NVT I2C address/IRQ/reset GPIO, Tianma supplies, and panel reset GPIO. Build #43 reports **DTB validation: PASS**.
- The validator checks the selected MP v2.1 tree only. It does not establish that GPIO numbers, polarity, panel sequence, or board identity match every physical POCO F1 variant; compare with the exact phone's golden DTB before boot claims.
- Changed Qualcomm SPMI haptics from module to built-in; Build #43 confirms an empty `modules.order`, avoiding an orphan haptics module in a package with `do.modules=0`.

## Implemented / present in source

- Linux 5.15 arm64 kernel tree and Beryllium target config.
- ZyC Clang 15.0.7-20260801 download with SHA-256 verification.
- ThinLTO enabled; FullLTO explicitly disabled.
- BakaSU Manual Hook pinned to `8b98ae9133db451b18069e162fd888742f7d2dd3`; CI integration and build pass. Runtime root grant/manager operation remains untested on device.
- Native kernel LZ4 compression, HC compression, and decompression Kconfig enabled.
- EROFS in-place decompression margin guard.
- Novatek NT36xxx touchscreen driver and Tianma/NVT DT compatible.
- EDT FocalTech driver has generic FT5452 and FT8719 compatible entries/contact-count data; this is not the full vendor FTS driver or firmware-upgrade implementation.
- One AnyKernel3 recovery ZIP for Beryllium, with the Build #43 nested installer archive inspected.
- BakaSU Manager debug APK included in CI artifact.

## Not complete / must not be advertised as complete

### Boot and ROM compatibility
- No physical-device boot validation or sustained boot/stress test has been recorded.
- Linux 5.15 to Linux 4.9 vendor compatibility remains unproven. Required checks include DT/DTB matching, vendor module ABI/symbol dependencies, initramfs/ramdisk expectations, boot image header/layout, firmware loading, SELinux/init interfaces, and critical peripheral bring-up.
- Proprietary modules compiled for Linux 4.9 are not automatically compatible with Linux 5.15.
- Recovery ZIP archive integrity and installer static inspection are passed, but that is not a safe-to-flash guarantee. Do not flash without a known-good boot backup and recovery restore path.

### Touchscreen and display variants
- NVT/Tianma: source/config/compile/compiled-DTB checks pass; runtime touch, display, suspend/resume, wake IRQ, DT2W/DT2S, and panel behavior remain untested.
- FTS/EBBG: full vendor FocalTech driver integration for Beryllium EBBG is NOT DONE. Generic EDT IDs are not equivalent to the SynThinkV1-5.4 vendor driver.
- Safe FT5452/FT8719 chip/project detection and firmware upgrade dispatch: NOT DONE.
- Firmware/pramboot provenance and hardware/project allowlist validation: NOT DONE. Automatic firmware flashing must remain disabled.
- Independent EBBG panel driver/DTB, power/DSI sequence, and package selector: NOT DONE.
- Independent DT2W and DT2S for NVT and FTS, including IRQ wake and suspend/resume validation: NOT DONE.
- FT5452 must not be bound to Beryllium EBBG without verified hardware identity.

### Root and kernel subsystems
- BakaSU Manual Hook: CI integration/build checks passed; runtime root grant/manager operation is NOT device-tested.
- Magisk compatibility: NOT device-tested.
- CPU/GPU, memory, thermal, camera, USB/data transfer/charging, and stutter behavior: require subsystem-specific audit, compile/runtime checks, and device tests before completion.

### Compression
- Upstream LZ4 v1.11.1 kernel port: NOT DONE. Existing kernel LZ4 Kconfig and EROFS margin guard do not mean upstream v1.11.1 is installed. See `LZ4_1.11.1_PORTING_AUDIT.md`.

## Remaining integrated work

1. Compare MP v2.1 DTS and panel/touch GPIO/polarity/timings against the exact ROM/device DTB.
2. Audit the actual target ROM boot image, vendor modules, symbols, firmware paths, and userspace kernel interfaces.
3. Complete upstream LZ4 v1.11.1 port and regression tests.
4. Port FTS vendor driver with verified chip/project detection and firmware allowlisting; keep firmware auto-flash disabled until proven.
5. Add and validate EBBG panel/DTB separately from Tianma/NVT; implement independent DT2W/DT2S and wake handling per variant.
6. Audit BakaSU and Magisk runtime behavior, then CPU/GPU, memory, thermal, camera, USB/charging, and stutter subsystems.
7. Perform controlled device boot, restore/rollback, repeated cold boots, suspend/resume, and sustained runtime tests.

## Reporting rule

Track each feature separately as: source present, config enabled, CI compiled, packaged, device tested. These states are not interchangeable.
