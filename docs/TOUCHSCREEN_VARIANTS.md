# Touchscreen variants — POCO F1 Beryllium

## Hardware mapping

| Panel | Touch controller | DT compatible | I2C address | Intended kernel variant |
|---|---|---|---:|---|
| Tianma | Novatek NT36672A | `novatek,nt36672a` | 0x62 | NVT |
| EBBG | FocalTech FT8719 | `focaltech,ft8719` | 0x38 | FTS |

The upstream Beryllium EBBG device tree ties the FT8719 touchscreen to the display panel for power sequencing. It is not safe to enable the EBBG touch node on the Tianma panel DTB or vice versa.

## Current source state

- NVT: the Beryllium Tianma DT compatible and NT36xxx OF match now both use `novatek,nt36672a`. The NT36xxx chip identification table contains NT36672A.
- FTS: the generic EDT FT5x06 driver now recognizes `focaltech,ft5452` (5 contacts) and `focaltech,ft8719` (10 contacts), and the driver is enabled in the build fragment.
- This generic support is only protocol/ID matching. It is not the Chimera vendor driver and does not contain its FT5452/FT8719 firmware-upgrade flow.
- Neither driver is currently certified for DT2W/DT2S in this project.

## Required port sequence

1. Port the Beryllium FocalTech vendor driver and its FT5452/FT8719 firmware-upgrade sources into a dedicated driver directory. Review firmware licensing and exact panel/controller revision before bundling any firmware.
2. Port the EBBG panel driver and device-tree power sequencing. Keep the FTS touchscreen on its own EBBG DTB.
3. Implement DT2W/DT2S with explicit suspend/resume and IRQ-wake handling for each controller.
4. Build both DTBs and validate that only the matching panel/touch controller is enabled in each.
5. Test cold boot, touch coordinates/multitouch, gesture wake, suspend battery drain, resume, charger attach/detach and display reset on real hardware.

## Safety rule

Do not advertise FT firmware upgrade or DT2W/DT2S as complete until source integration, CI build, and physical-device tests all pass.
