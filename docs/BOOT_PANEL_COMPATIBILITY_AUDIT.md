# Beryllium boot and touchscreen compatibility audit

Updated: 2026-12-19  
Priority: boot the supplied ArrowOS MP v2.1 hardware pairing: GVO RM69299 panel plus Novatek NT36672A touchscreen. Keep FTS/EBBG as a separate, unvalidated variant.  
Target: POCO F1 / Beryllium, Linux 5.15 kernel on existing ROM/vendor stack reporting Linux 4.9.

## CI evidence

- Build #43 for commit `178ca3cbfae9620f687ebc88aa7a882f17a75c3f` on `audit/nvt-dt-schema` completed successfully (run `50362280872`). All 13 steps passed, including kernel/DTB/modules compilation, compiled-FDT validation, recovery ZIP creation, archive checks, and artifact upload.
- Build #43 artifact ID: `17257326536`; size 101,011,920 bytes; SHA-256 `e60c5f986edb759a79aaee8ded3c48fb6aa347bd4a8fc05bd6aa3e950d363cf1`.
- The downloaded outer artifact and nested recovery ZIP were inspected. The nested ZIP passed integrity testing, contains `Image.gz-dtb`, and its shipped `anykernel.sh` uses Beryllium / A-only `boot`, `split_boot`, and `flash_boot`; unrelated example edits for tuna/init.rc are absent.
- Build #43's compiled DTB validator printed **DTB validation: PASS** for the earlier NVT/Tianma configuration. That panel selection has since been superseded by the GVO RM69299 MP v2.1 port described below; Build #43 does not validate the new GVO driver.
- Build #42 on `main` also succeeded but predates these branch-only changes.
- This is build/package/static archive evidence only. No physical boot, display, touchscreen, suspend/wake, camera, modem, USB, charging, thermal, or stress-test evidence exists.

## Known-good donor: SynThinkV1-5.4

The user identifies https://github.com/synarwars/SynThinkV1-5.4 as the physically boot-tested donor. Audited main revision: c4dbc6cb205c12497d8c9810641ff560d6785fe2 (Linux 5.4.302).

- compile.sh defaults to VARIANT=se; patches/fstab/fstab-default.patch defines system, system_ext, and vendor, mapping system_ext to /dev/block/platform/soc/1d84000.ufshc/by-name/cust. Treat this as the user's known-good System-Ext mapping reference, then verify against the target ROM's fstab and partition map.
- The donor P0 DTS selects dsi_tianma_fhd_nt36672a_video and carries a separate EBBG FT8719 panel node. This is donor P0 behavior, not the actual supplied ArrowOS MP v2.1 panel selection; the user's MP v2.1 boot image selects GVO FHD RM69299 command mode.
- The same DTS contains Novatek novatek@62 and FocalTech focaltech@38 nodes. It documents NVT-before-FTS probe order because a failed NVT ID probe releases shared GPIOs for FTS. Preserve this arbitration behavior when porting.
- Board config enables vendor NVT and FTS drivers (CONFIG_TOUCHSCREEN_NT36XXX_MI845=y, CONFIG_TOUCHSCREEN_FTS_MI=y).
- Build #25 on main succeeded and produced flash ZIP artifact 17255401793; this is CI build/package evidence. The physical boot claim is user-reported, not CI-reported.
- Do not copy the entire 5.4 defconfig/toolchain policy into 5.15: the 5.4 defconfig sets CONFIG_LTO_NONE=y, and host-side LZ4 1.11.1 in its workflow is not proof of an upstream in-kernel LZ4 port.

## System-Ext layout

The user's ROM is confirmed to use System-Ext. The 5.4 donor maps system_ext to the cust partition in its default fstab patch. The target 5.15 build must compare this mapping to the actual ROM fstab/by-name table. The recovery kernel installer targets only the A-only boot partition; it must never flash system_ext or cust.

## MP v2.1 GVO / NVT path

Current target DTS:
- Panel compatible: `gvo,rm69299-1080p-cmd-display`.
- Touch compatible: `novatek,nt36672a`.
- I2C address: `0x62`.
- Touch IRQ: TLMM GPIO 31, edge-rising.
- Touch reset: TLMM GPIO 32, active-high; DTS uses `reset-gpios` to match the driver's descriptor lookup.
- Panel supplies: PM8998 L14 `vddio` plus GPIO35 active-high fixed `vci`.
- Panel reset: TLMM GPIO 6, active-low; TE: TLMM GPIO 10, active-high.
- Panel driver: `drivers/gpu/drm/panel/panel-gvo-rm69299.c`, command mode, 1080x2248@60.
- Touch driver: `drivers/input/touchscreen/nt36xxx.c`.

Assessment:
- Source/config integration: PRESENT; current GVO build validation is PENDING.
- Compiled MP v2.1 DTB assertions for GVO/VCI/TE: PENDING current workflow result.
- Correct panel/touch pairing on the actual handset: NOT DEVICE VERIFIED.
- DT2W/DT2S and wake IRQ behavior: NOT IMPLEMENTED AS AN INDEPENDENT, VERIFIED USER-CONTROLLABLE FEATURE.
- Suspend/resume and long-duration touch stability: NOT TESTED.

## MP v2.1 boot priority and validation

- Initial boot target: GVO RM69299 command-mode panel plus Novatek NT36672A touchscreen, matching the supplied ArrowOS MP v2.1 DTB.
- FTS/EBBG is deliberately out of scope for the first boot image until its own driver, panel DTB, and power sequence are complete.
- The compiled-FDT script checks the selected MP v2.1 identity, GVO panel binding, VDDIO/VCI regulators, reset and TE GPIOs, and NVT touch wiring. It is not a substitute for physical panel/touch validation.
- Do not call NVT boot-safe until the exact handset boots with display/touch, suspend/resume, storage, radio, USB and charging verified.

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

A green GitHub Actions run, a valid ZIP archive, and successful DTB compilation are necessary but insufficient. Do not label this kernel boot-safe until the exact configuration has passed the above checks on the actual Beryllium hardware and target ROM.

## Novatek panel lifecycle follow-up

- Commit fa8e64d: disable before unprepare on driver removal; use sleep-capable reset GPIO access.
- This does not implement EBBG support or establish boot success. No device test performed.


### GVO RM69299 command-table port — 2026-12-22

The MP v2.1 GVO panel's donor DTSI begins its on-command table with the DCS page-select write `FE 00`, before brightness `51 00 00`, TE enable `35 00`, sleep-out `11`, and display-on `29`. The 5.15 panel driver now sends this exact order with the 10 ms and 120 ms delays. The off path sends display-off then sleep-in with the 60 ms delay. The DSI host is configured for command mode; VDDIO/VCI and reset/TE GPIOs match the supplied ArrowOS MP v2.1 DTB. CI checks the source/config/DTB wiring. This remains a source-level port until the panel is validated on device.
