# Beryllium boot and touchscreen compatibility audit

Updated: 2026-12-19
Priority: boot the NVT/Tianma configuration first; do not include FTS/EBBG in this initial boot target.
Target: POCO F1 / Beryllium, Linux 5.15 kernel on existing ROM/vendor stack reporting Linux 4.9.

## CI evidence

Build #38 for commit `8ee5b895e71d11fe540d869a8a74380e14edf8e3` completed successfully. The build produced `Image.gz`, checked the Beryllium DTB and `Module.symvers`, collected the BakaSU manager APK, created the AnyKernel3 ZIP, passed `unzip -t`, and uploaded artifact ID `17250576175`.

This is build/package evidence only. There has been no physical boot, touchscreen runtime, suspend/wake, camera, modem, USB, charging, thermal, or stress-test evidence.

## NVT / Tianma path

Current DTS:
- Panel compatible: `tianma,fhd-video`.
- Touch compatible: `novatek,nt36672a`.
- I2C address: `0x62`.
- Reset line: GPIO 32, active-high; DTS uses `reset-gpios` (plural) to match the driver's `devm_gpiod_get_optional(..., "reset", ...)` lookup. Hardware behavior remains unverified until device testing.
- Touch driver: `drivers/input/touchscreen/nt36xxx.c`.
- Config fragment enables `CONFIG_TOUCHSCREEN_NT36XXX=y` and `CONFIG_DRM_PANEL_NOVATEK_NT36672A=y`.

Assessment:
- Source/config/build integration: PRESENT / CI BUILD PASSED.
- Correct panel and touch pairing on the actual handset: NOT DEVICE VERIFIED.
- DT2W/DT2S and wake IRQ behavior: NOT IMPLEMENTED AS AN INDEPENDENT, VERIFIED USER-CONTROLLABLE FEATURE.
- Suspend/resume and long-duration touch stability: NOT TESTED.

## NVT boot priority and validation

- Initial boot target: the existing Tianma panel plus Novatek NT36672A touchscreen only.
- FTS/EBBG is deliberately out of scope for the first boot image until its own driver, panel DTB, and power sequence are complete.
- Do not call NVT boot-safe until the corrected tree builds, the generated DTB is inspected, and the exact handset boots with display/touch, suspend/resume, storage, radio, USB and charging verified.

## FTS / EBBG path

Current source `drivers/input/touchscreen/edt-ft5x06.c` has generic EDT compatible entries for `focaltech,ft5452` and `focaltech,ft8719`. This is generic EDT protocol support; it is not the full FocalTech vendor driver and does not implement the requested firmware upgrade flow.

Assessment:
- Generic FT5452/FT8719 EDT IDs: PRESENT / CI BUILD PASSED.
- Beryllium EBBG panel and FTS hardware path: NOT VERIFIED.
- Vendor FocalTech driver port: NOT DONE.
- Safe chip/project-ID detection and FT5452/FT8719 firmware dispatch: NOT DONE.
- Firmware/pramboot allowlist and rollback/recovery behavior: NOT DONE.
- Independent FTS DT2W/DT2S and IRQ wake: NOT DONE.
- FTS suspend/resume and firmware upgrade tests: NOT DONE.

Do not flash firmware based solely on a compatible string or panel name. Firmware must be selected only after reading and validating the controller identity and project ID against a documented hardware allowlist.

## Can both variants be called safe?

No. NVT/Tianma has a compiled source path, but no physical verification. FTS/EBBG is incomplete and lacks the vendor upgrade path. Neither path is currently certified safe for a boot/flash recommendation, and the FTS path must not be selected by a recovery installer yet.

## Boot compatibility gates

Before any production flash recommendation:
1. Confirm exact device panel/touch controller identity from the running ROM/device tree and controller ID.
2. Compare the target ROM's boot image header, page size, cmdline, ramdisk/init layout, DTB placement and bootloader expectations.
3. Resolve required vendor modules and symbols against the target vendor image; a Linux 4.9 vendor module is not automatically ABI-compatible with Linux 5.15.
4. Check critical Qualcomm interfaces: regulators, clocks, interconnect, reserved memory, firmware loading, display/DSI, touch IRQ/GPIO, storage, modem, audio, camera, USB and charging.
5. Boot with a known-good restore route; capture early console/last_kmsg/pstore and Android boot logs.
6. Verify touchscreen input, display, storage, radio, camera, USB data, charging, thermal throttling, memory pressure, suspend/resume and root manager.
7. Run repeated cold boots and sustained workload/suspend cycles; check for panics, watchdog resets, thermal instability and input/display regressions.

## Release gate

A green GitHub Actions run, a valid ZIP archive, and successful DTB compilation are necessary but insufficient. Do not label either panel variant boot-safe until the exact variant has passed the above checks on the actual Beryllium hardware and target ROM.


## Device-tree binding consistency follow-up — 2026-12-19

- Panel binding now matches the actual driver OF match table and current Beryllium DTS: `tianma,fhd-video` is the sole compatible, `vddio-supply` is required, and reset is described active-low to match GPIO 6 in the DTS.
- NT36xxx touchscreen binding now permits `novatek,nt36672a` as well as `novatek,nt36525`; the example uses the Beryllium NVT I2C address, IRQ and reset GPIO contract.
- CI checks these schema contracts and rejects the obsolete `vddi0-supply` spelling. This does not replace running `dtbs_check`/schema validation or physical display/touch testing.


## CI evidence update — 2026-12-19

- Build #40 (commit `4b76a950174d39ae5d35bb080cc1efed21fbb8b0`) completed successfully, including kernel/DTB/modules build, AnyKernel3 ZIP creation and archive integrity validation. Artifact ID `17252502924`, SHA-256 `c8d4bc4bccf6ef4c1a9e4b891923092e361a65d0d27a87e9b35cf245983c22ee`.
- Build #42 on `main` completed successfully (run `50357955287`). Its logs confirm kernel image creation, recovery ZIP integrity checks, and artifact upload. The branch-only FDT validator and AnyKernel changes still require their own CI run.
- Follow-up schema alignment and explicit NVT I2C/IRQ/reset wiring assertions are staged on `audit/nvt-dt-schema`; they require a subsequent CI run after integration.


## Recovery installer template audit — 2026-12-19

The nested AnyKernel3 ZIP from Build #40 was extracted and inspected. Its inherited upstream template contained unrelated ramdisk operations for other devices (`init.rc` cgroup replacement plus `init.tuna.rc` and `fstab.tuna` edits). Those operations are not part of the Beryllium kernel requirements and must not be shipped. Build #40's ZIP is therefore retained as a compile/package diagnostic artifact only and must not be flashed. The workflow sanitizer is included in the current revision: it removes the unrelated block, uses `split_boot` / `flash_boot` with `KERNEL=Image.gz-dtb`, matching the known-good SynThink-5.4 installer approach and avoiding ramdisk unpack/repack, and checks the final archive for forbidden edits. The sanitizer was tested against the exact AnyKernel3 script extracted from Build #40 and passed locally; it still needs a full GitHub Actions build and archive inspection.


## Module packaging audit — 2026-12-19

The Build #40 artifact contained one generated module, `drivers/input/misc/qcom-spmi-haptics.ko`, while AnyKernel3 was configured with `do.modules=0` and the artifact did not install modules. This would leave that driver unavailable as a module. The current revision changes `CONFIG_INPUT_QCOM_SPMI_HAPTICS` from module to built-in and adds CI checks for the built-in config and an empty `modules.order`. This keeps the kernel release self-contained and avoids introducing a 5.15 module into the user's 4.9 vendor module environment. The next build must confirm the module list is empty.
