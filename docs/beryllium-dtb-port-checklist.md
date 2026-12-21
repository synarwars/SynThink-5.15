# Beryllium 5.15 device-tree port checklist

Reference: https://github.com/synarwars/SynThinkV1-5.4/tree/HEAD/arch/arm64/boot/dts/xiaomi/beryllium

## Source inventory
- P0 v2.1: beryllium-p0-v2.1.dts, board-id <60 0>
- P1 v2.1: beryllium-p1-v2.1.dts, board-id <61 0>
- P2 v2.1: beryllium-p2-v2.1.dts, board-id <62 0>
- MP v2.1: beryllium-mp-v2.1.dts, board-id <69 0>
- P0 v2: beryllium-p0-v2.dts, board-id <60 0>; distinct SoC revision, not a fifth unique board ID.

## Port review (not yet verified)
- [ ] Resolve each source include against 5.15 bindings; do not copy the downstream SoC tree wholesale.
- [ ] Compare reserved-memory base, size, no-map and overlaps with known working 4.9 and firmware.
- [ ] Compare panel compatible, reset GPIO, supplies, DSI endpoints and timing for each variant.
- [ ] Compare touch compatible, I2C address, interrupt, reset, firmware and pinctrl for each variant.
- [ ] Check board-id, msm-id and SoC revision against bootloader selection.
- [ ] Compile every DTB and inspect flattened properties with dtc.
- [ ] Verify actual boot image DTB/DTBO layout before AnyKernel installation.
- [ ] Test boot and recovery on hardware; keep known working boot image available.

Do not concatenate duplicate board IDs without verifying bootloader matching. DTB and DTBO are not interchangeable.
