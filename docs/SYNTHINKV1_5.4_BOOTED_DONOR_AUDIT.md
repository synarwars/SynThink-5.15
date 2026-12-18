# SynThinkV1-5.4 known-good donor audit

Audited: 2026-12-19
Donor repository: https://github.com/synarwars/SynThinkV1-5.4
Donor ref: `main`
Donor tree: `c4dbc6cb205c12497d8c9810641ff560d6785fe2`
Target: SynThink-5.15 / POCO F1 (Beryllium)

## Provenance and interpretation

The user identifies SynThinkV1-5.4 as the already boot-tested baseline on their Beryllium device. This audit treats it as the primary device-specific donor/reference for display, touchscreen, DTS, and board integration. The user's physical boot report is accepted as project input; this repository inspection does not independently reproduce that boot test.

The donor is a complete Linux 5.4.302 arm64 Qualcomm SDM845/Xiaomi kernel tree, not merely a driver drop. Its Beryllium configuration is `arch/arm64/configs/vendor/synthink_defconfig`, and its CI workflow is `.github/workflows/synthink-build.yml`.

## Findings: display and touchscreen

### Display

The donor has two separate Beryllium panel command/timing descriptions:

- `arch/arm64/boot/dts/xiaomi/beryllium/display/dsi-panel-tianma-fhd-nt36672a-video.dtsi`
- `arch/arm64/boot/dts/xiaomi/beryllium/display/dsi-panel-ebbg-fhd-ft8719-video.dtsi`

Its board overlay `beryllium-p0.dtsi` wires both panel nodes to the same board reset GPIO (TLMM 6), selects the Tianma panel as the default DSI panel, and has explicit supply references for each panel. The two panel command tables and timing values differ; they must remain separate hardware variants.

The 5.4 display implementation is Qualcomm downstream MDSS/GCDB (`qcom,mdss-dsi-*` properties). The 5.15 target is DRM/panel based. Therefore, port the actual panel command sequences, timings, reset/power ordering, and supply semantics into the 5.15 DRM panel drivers; do not paste the old MDSS DTS nodes into the 5.15 tree or assume the property names are interchangeable.

### Touchscreen

The donor board DTSI contains both controllers on QUPv3 SE14:

- NVT at I2C address `0x62`, compatible `novatek,NVT-ts_mi845`.
- FocalTech at I2C address `0x38`, compatible `focaltech,focal`.

The donor explicitly documents that NVT must be declared before FTS because a failed NVT identity probe releases shared GPIOs for FTS. Both use the shared touch IRQ/reset wiring (TLMM GPIO 31 / GPIO 32) and have controller-specific configuration. This probe ordering and shared-resource ownership are important; do not enable both target drivers concurrently unless the 5.15 port reproduces safe detection and GPIO handoff.

The donor includes the full vendor FTS MI implementation under `drivers/input/touchscreen/focaltech_touch_mi/`, including core, I2C, gesture, ESD, flash, point-report checking, and separate FT5452 / FT8719 upgrade units. This is substantially more complete than generic EDT FT5x06 protocol support. However, the donor's `focaltech_config.h` must still be audited for its configured chip/project selection before enabling firmware upgrades; the presence of both upgrade source files is not proof of safe automatic chip dispatch.

The donor also contains NVT code under `drivers/input/touchscreen/nt36xxx_los/` and a separate `nt36xxx/` tree. The Beryllium defconfig enables `CONFIG_TOUCHSCREEN_NT36XXX_MI845=y` and `CONFIG_TOUCHSCREEN_FTS_MI=y`.

### NVT property/API mismatch

The 5.4 NVT node uses vendor-specific properties such as `novatek,reset-tddi`, `novatek,reset-gpio`, `novatek,irq-gpio`, vendor regulator-name properties, pinctrl states, and a two-entry firmware configuration array. The 5.15 target uses a different driver/DT binding style (`novatek,nt36672a`, generic `reset-gpios`, `interrupts`, and regulator supplies). These are not drop-in compatible. The 5.15 DTS must be derived from the physical wiring and translated to the exact 5.15 driver API, while preserving the known-good board values and firmware mapping.

## Build/package facts from donor

- Kernel config header identifies Linux/arm64 5.4.302.
- Donor build script creates `Image.gz-dtb` and a single AnyKernel3 ZIP for Beryllium.
- AnyKernel3 installer targets the A-only `boot` partition.
- Build script defaults to System-Ext variant (`se`) and offers NSE and Dynamic variants; it also has GPU OC profiles. These are packaging/fstab choices, not alternate kernel hardware DTBs.
- Donor config explicitly uses `CONFIG_LTO_NONE=y`; this known-good 5.4 config is not evidence that ThinLTO is required for boot.
- The 5.4 CI workflow checks compilation and ZIP integrity. It does not independently prove a physical boot; the known-good boot status here is based on the user's report.

## What must be carried into 5.15

1. Re-audit and translate both Tianma and EBBG panel command sequences, timing, power rails, reset sequence, backlight and display parameter behavior into DRM panel implementations.
2. Port the Beryllium vendor FTS MI driver functionality, with strict controller/project ID detection and a firmware/pramboot allowlist. Keep automatic firmware flashing disabled until hardware IDs and firmware provenance are verified.
3. Preserve NVT-before-FTS probe ordering and implement safe shared GPIO acquisition/release so only the matching controller binds.
4. Translate NVT vendor DT properties to the 5.15 driver binding deliberately; do not mechanically rename properties.
5. Build and validate separate Tianma/NVT and EBBG/FTS DT configurations. The default first-boot image remains Tianma/NVT until each variant has its own validation.
6. Compare board identity, regulators, pinctrl, reserved memory, DSI PHY/clock configuration and all Beryllium peripherals with this donor before changing target DTS.

## Current 5.15 status after comparison

- Existing 5.15 NVT/Tianma path has passed CI compilation and compiled-FDT assertions, but has not been boot-tested on the device.
- 5.15 currently has a generic EDT FocalTech entry, not the donor's complete vendor FTS MI port.
- Independent EBBG panel implementation/DTB and FTS wake/suspend handling remain incomplete.
- This donor comparison improves the source of truth for the next porting steps; it does not certify the 5.15 kernel as bootable or flash-safe.
