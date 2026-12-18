# SynThinkV1-5.4 source donor audit

Audited: 2026-12-19  
Target: SynThink-5.15 / Xiaomi POCO F1 (Beryllium)  
Donor: https://github.com/synarwars/SynThinkV1-5.4  
Donor revision: `ba1c78e89dedc565e4d859ef10db5df975b46524`

## Scope and repository shape

The donor is a full Linux 5.4 kernel source tree, not merely a driver overlay. The recursive Git tree returned more than 74,000 entries (the GitHub tree response was truncated), and targeted paths confirm the complete kernel layout, including architecture DTS, touchscreen drivers, panel data, Kconfig and Makefiles.

Beryllium-specific donor paths include:

- `arch/arm64/boot/dts/xiaomi/beryllium/`
- `arch/arm64/boot/dts/xiaomi/beryllium/display/dsi-panel-tianma-fhd-nt36672a-video.dtsi`
- `arch/arm64/boot/dts/xiaomi/beryllium/display/dsi-panel-ebbg-fhd-ft8719-video.dtsi`
- `drivers/input/touchscreen/nt36xxx/`
- `drivers/input/touchscreen/nt36xxx_los/`
- `drivers/input/touchscreen/focaltech_touch_mi/`
- `drivers/gpu/drm/panel/`

## NVT / Tianma findings

The donor contains a vendor Novatek NT36xxx driver split into `nt36xxx.c`, firmware update, extended proc, and MP/control-RAM units. Its header enables hardware reset, proc interfaces, MP support, and names a firmware file. The main source has conditional display-notifier paths and optional trusted-touch code.

Porting cautions:

- The donor header contains legacy numeric GPIO constants (`NVTTOUCH_RST_PIN 980`, `NVTTOUCH_INT_PIN 943`). Do not carry these into the 5.15 DT-based driver; use verified descriptor-based GPIO/IRQ resources from the target DT.
- Trusted-touch code is conditional on `CONFIG_NOVATEK_TRUSTED_TOUCH` and includes vendor Haven headers. It is not self-contained for this target and must not be enabled without its dependent Qualcomm trusted-VM interfaces.
- Firmware update and MP/proc functionality are additional vendor features, not prerequisites for the first stable boot. Keep firmware flashing disabled until controller/project identity and firmware provenance are verified.
- The donor Tianma panel file is legacy Qualcomm MDSS/GCDB data. The 5.15 target uses a DRM panel driver and a different DT binding model. Do not copy the old MDSS node or command tables wholesale; compare panel timing, DSI command sequence, reset, and supply behavior individually.

The target 5.15 NVT/Tianma path currently uses:
- `drivers/input/touchscreen/nt36xxx.c`
- `drivers/gpu/drm/panel/panel-novatek-nt36672a.c`
- `compatible = "novatek,nt36672a"` at I2C address 0x62
- `compatible = "tianma,fhd-video"` with `vddio`, `vddpos`, `vddneg` and reset GPIO 6 active-low
- NVT IRQ GPIO 31 edge-rising and reset GPIO 32 active-high

These target wiring values are currently enforced by the compiled-FDT validation script on the audit branch, but must still be checked against a golden DTB/device tree from the exact handset before claiming hardware correctness.

## FTS / EBBG findings

The donor includes a vendor FocalTech MI driver with core, I2C, gesture, ESD, flash, and separate FT5452/FT8719 upgrade units. Its Makefile builds both upgrade units. However, `focaltech_config.h` hardcodes `FTS_CHIP_TYPE _FT8719`; the presence of both upgrade source files does not prove safe runtime selection.

The donor also has an EBBG FT8719 panel timing file. This is useful as a source reference, but a complete 5.15 EBBG path still requires a compatible DRM panel driver, a separate validated DTB, correct GPIO/regulator/DSI sequencing, and safe controller/project-ID-based firmware dispatch. Do not merge FTS/EBBG into the initial NVT/Tianma boot target.

## Porting decision

1. Use SynThinkV1-5.4 as the primary donor for feature/source discovery and hardware-specific Beryllium reference data.
2. Keep SynThink-5.4 as the known-good build/boot behavior baseline and SynThink-5.10 as the boot image/DTB/installer reference.
3. Port small, isolated changes to 5.15 with API review and CI coverage; never copy the entire 5.4 driver subtree into 5.15.
4. Stabilize NVT/Tianma first. Keep FTS/EBBG as a separate follow-up target.
5. Treat compilation, DTB structural validation, recovery ZIP integrity, and physical boot as distinct gates.

## Status

- Complete donor repository identified and targeted Beryllium source paths inspected: DONE.
- NVT vendor implementation and legacy dependencies reviewed: PARTIAL; deeper behavior/API comparison remains.
- FTS donor configuration and firmware-selection risk identified: DONE.
- Porting vendor FTS/EBBG to 5.15: NOT DONE.
- Exact handset golden-DTB comparison: NOT DONE.
- Device-level boot, display, touch, suspend/resume, and stress tests: NOT DONE.
