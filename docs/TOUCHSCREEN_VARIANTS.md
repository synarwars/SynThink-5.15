# Touchscreen variants — POCO F1 Beryllium

## Hardware mapping

| Panel | Touch controller | DT compatible | I2C address | Intended variant |
|---|---|---|---:|---|
| Tianma | Novatek NT36672A | current downstream tree: `novatek,nt36672a`; upstream binding: `novatek,nt36672a-ts` | confirm from exact board revision | NVT |
| EBBG | FocalTech FT8719 | `focaltech,ft8719` | 0x38 | FTS |

The EBBG panel is not just a touchscreen-controller change. It requires the matching EBBG DRM panel, DSI mode, supply rails, reset sequence, backlight setup and a separate DTB. Do not enable NVT and FTS nodes together in a production DTB.

FT5452 support exists in the donor vendor source, but it must not be treated as the POCO F1 EBBG controller without physical panel/controller identification.

## Current SynThink-5.15 state

- Latest CI run #34 (commit `ea3f5d04f1f4416e2cf6b3ae98b616d90c0f2ca1`) succeeded, including kernel, DTB/modules and recovery ZIP packaging.
- NVT: current in-tree NT36xxx driver has NT36672A chip identification and an OF match for `novatek,nt36672a`; current board DTS describes the Tianma path.
- FTS: generic `edt-ft5x06` driver has FT5452 and FT8719 ID entries. This is basic protocol/ID matching only.
- Donor repo `SynThinkV1-5.4` contains the vendor FocalTech driver under `drivers/input/touchscreen/focaltech_touch_mi/`, with separate FT5452 and FT8719 upgrade compilation units.
- Donor repo contains a vendor Novatek implementation under `drivers/input/touchscreen/nt36xxx_los/`, including firmware update, proc and optional MP-control code. The current target uses a different NT36xxx driver; do not combine them without reconciling APIs and firmware behavior.
- Full vendor FTS/NVT drivers, firmware upgrade support and dedicated gesture implementations are not yet ported.
- EBBG panel driver and standalone EBBG DTB are not yet in this branch.
- DT2W/DT2S is not yet implemented and verified independently for either variant.

## Port/integration requirements

1. FTS: port the complete driver as a dedicated subtree; include all source/header dependencies; wire Kconfig and Makefile; review all firmware blobs for licensing, provenance, project ID and exact controller revision. Keep FT5452 and FT8719 upgrade paths guarded by detected chip/project IDs.
2. NVT: compare donor firmware-update/proc/MP-control implementation with the current target driver. Select one coherent implementation and port only the needed compatible features; avoid duplicate driver registration or conflicting sysfs/proc interfaces.
3. EBBG display: port the EBBG FT8719 DRM panel driver to the target 5.15 DRM/MIPI-DSI APIs, add panel Kconfig/Makefile entries, regulators, reset and DSI sequencing, then add a separate EBBG DTS/DTB.
4. Split build variants: Tianma/NVT DTB and EBBG/FTS DTB must each enable only the matching touch and panel nodes.
5. Gestures: implement DT2W and DT2S separately for NVT and FTS. Verify IRQ wake enable/disable, gesture mode entry, power rails, suspend/resume ordering, screen-off behavior and no spurious wakeups.
6. CI: compile both variants, verify expected DT compatible strings and absence of the opposite controller, package the correct DTB with the matching kernel.
7. Hardware: test cold boot, coordinates, multitouch, firmware version/update, gesture wake, suspend drain, resume, display reset and charger attach/detach on the actual panel variants.

## Validation rule

A source port is not complete until it is wired into the kernel tree and configuration, both relevant variants compile, and the intended behavior is tested on physical hardware. Do not advertise firmware upgrade or DT2W/DT2S as complete before those gates pass.
