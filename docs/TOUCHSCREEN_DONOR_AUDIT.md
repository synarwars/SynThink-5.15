# Touchscreen donor audit — SynThinkV1-5.4

Audited: 2026-12-18
Target: Linux 5.15 / Xiaomi POCO F1 (Beryllium)

## Donor source inspected

Repository: https://github.com/synarwars/SynThinkV1-5.4

### FocalTech vendor subtree

`drivers/input/touchscreen/focaltech_touch_mi/` contains:
- Core, I2C, gesture, ESD, flash, extended-mode and point-report-check units.
- Separate `focaltech_upgrade_ft5452.c` and `focaltech_upgrade_ft8719.c` units.
- Firmware includes `fw_ft8719_e10.i` and `fw_ft3518_e5.i`, plus FT8719 pramboot.
- Kconfig symbol `TOUCHSCREEN_FTS_MI`; Makefile builds a composite `focaltech_fts_mi.o`.

### Important donor limitations (do not blindly enable)

- Donor `focaltech_config.h` hardcodes `FTS_CHIP_TYPE _FT8719`.
- The same config enables automatic firmware upgrade and gestures at compile time.
- Firmware selection uses project strings `e10` and `e5`; the firmware header/project identity must be matched to the actual panel/controller before flashing.
- The Makefile compiles both upgrade units, but that alone does not prove the runtime driver safely selects the correct FT5452/FT8719 protocol and firmware. The configuration and upgrade-function dispatch must be audited together.
- The driver uses older vendor interfaces and has compatibility-sensitive code (notably power supply, DRM/fb notifier, procfs, GPIO/pinctrl and suspend paths). A Linux 5.4 donor is not automatically a Linux 5.15 port.
- Firmware blobs are not to be auto-flashed until exact hardware/project IDs and blob provenance are confirmed. A wrong touchscreen firmware can disable touch input.

## POCO F1 hardware identity

The upstream Beryllium EBBG device tree uses the EBBG FT8719 panel and a FocalTech FT8719 touchscreen at I2C address 0x38. The POCO F1 Tianma variant uses Novatek NT36672A touch. FT5452 support is generic FocalTech support, but the upstream reference identifies FT5452 with Shift6mq, not Beryllium EBBG.

References:
- FocalTech FTS upstream patch series (driver + Beryllium EBBG DTS): https://marc.info/?l=devicetree&m=168152410631181&w=2
- Linux input patch adding FT5452 and FT8719 IDs to EDT: https://lkml.iu.edu/hypermail/linux/kernel/2405.2/04443.html
- Patch diff: https://git.zx2c4.com/linux-rng/commit/drivers?id=832f54c9ccd3a3f32d1db905462d3c58b4df52bd

The upstream EDT patch adds compatible data and maximum contact counts (FT5452: 5, FT8719: 10). It does not provide the donor vendor's firmware-upgrade implementation. These are separate capabilities and must not be conflated.

## Porting decision

1. For Beryllium EBBG, first establish a safe FT8719 path with matching DT, regulator/reset/IRQ wiring and panel driver.
2. Keep FT5452 upgrade code compiled/available only as an explicitly separate supported controller path; do not bind it to Beryllium EBBG by default.
3. Refactor chip/project detection so firmware selection is based on verified controller and project identity, not a single global `FTS_CHIP_TYPE` define.
4. Disable automatic firmware flashing until the chip/project allowlist and firmware integrity checks are implemented and tested. Provide explicit opt-in update only after validation.
5. Implement and validate DT2W/DT2S per controller with proper IRQ wake and suspend/resume handling.
6. Keep Tianma/NVT and EBBG/FTS DTBs mutually exclusive; build and package both separately.

## Current completion status

- Donor tree and relevant source units inspected: DONE.
- Hardware distinction (Beryllium EBBG FT8719 vs generic FT5452): VERIFIED from upstream references.
- Vendor FTS driver port to target 5.15: NOT DONE.
- Safe per-chip firmware upgrade selection: NOT DONE.
- EBBG DRM panel + independent EBBG DTB: NOT DONE.
- Independent NVT and FTS DT2W/DT2S: NOT DONE.
- Device-level test: NOT DONE.

A build must not be advertised as touchscreen-complete until both variants compile, the selected DTB matches the physical panel, firmware cannot be mismatched, and wake/suspend/resume are tested on hardware.
