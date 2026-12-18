# Beryllium boot and touchscreen compatibility audit

Updated: 2026-12-19  
Priority: boot the NVT/Tianma configuration first; do not include FTS/EBBG in this initial boot target.  
Target: POCO F1 / Beryllium, Linux 5.15 kernel on existing ROM/vendor stack reporting Linux 4.9.

## CI evidence

- Build #43 for commit `178ca3cbfae9620f687ebc88aa7a882f17a75c3f` on `audit/nvt-dt-schema` completed successfully (run `50362280872`). All 13 steps passed, including kernel/DTB/modules compilation, compiled-FDT validation, recovery ZIP creation, archive checks, and artifact upload.
- Build #43 artifact ID: `17257326536`; size 101,011,920 bytes; SHA-256 `e60c5f986edb759a79aaee8ded3c48fb6aa347bd4a8fc05bd6aa3e950d363cf1`.
- The downloaded outer artifact and nested recovery ZIP were inspected. The nested ZIP passed integrity testing, contains `Image.gz-dtb`, and its shipped `anykernel.sh` uses Beryllium / A-only `boot`, `split_boot`, and `flash_boot`; unrelated example edits for tuna/init.rc are absent.
- Build #43's compiled DTB validator printed **DTB validation: PASS** for the configured MP v2.1 identity and NVT/Tianma wiring.
- Build #42 on `main` also succeeded but predates these branch-only changes.
- This is build/package/static archive evidence only. No physical boot, display, touchscreen, suspend/wake, camera, modem, USB, charging, thermal, or stress-test evidence exists.

## NVT / Tianma path

Current DTS:
- Panel compatible: `tianma,fhd-video`.
- Touch compatible: `novatek,nt36672a`.
- I2C address: `0x62`.
- Touch IRQ: TLMM GPIO 31, edge-rising.
- Touch reset: TLMM GPIO 32, active-high; DTS uses `reset-gpios` to match the driver's descriptor lookup.
- Panel supplies: `vddio`, `vddpos`, `vddneg`.
- Panel reset: TLMM GPIO 6, active-low.
- Touch driver: `drivers/input/touchscreen/nt36xxx.c`.
- Panel driver: `drivers/gpu/drm/panel/panel-novatek-nt36672a.c`.

Assessment:
- Source/config/build integration: PRESENT / CI BUILD PASSED.
- Compiled MP v2.1 DTB assertions: PASS.
- Correct panel/touch pairing on the actual handset: NOT DEVICE VERIFIED.
- DT2W/DT2S and wake IRQ behavior: NOT IMPLEMENTED AS AN INDEPENDENT, VERIFIED USER-CONTROLLABLE FEATURE.
- Suspend/resume and long-duration touch stability: NOT TESTED.

## NVT boot priority and validation

- Initial boot target: existing Tianma panel plus Novatek NT36672A touchscreen only.
- FTS/EBBG is deliberately out of scope for the first boot image until its own driver, panel DTB, and power sequence are complete.
- The compiled-FDT script checks the selected MP v2.1 identity and selected wiring. It is not a substitute for comparing the exact phone's ROM DTB and GPIO/pinctrl configuration.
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
