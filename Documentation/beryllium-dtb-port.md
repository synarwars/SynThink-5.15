# Beryllium 5.15 DTB port: work log

Status: incomplete; do not flash these as a new five-board release.

## Donor findings (SynThinkV1-5.4 main)
- P1 board fragment includes P0; P2 includes P1; MP includes P2.
- P0 v2 and P0 v2.1 use different SoC revision includes but share board ID 60.
- Board IDs: P0 60, P1 61, P2 62, MP 69 (second cell 0).
- The donor P0 fragment includes downstream camera, audio and common
  display infrastructure. Its panel references and regulator bindings
  cannot be copied verbatim into the 5.15 mainline-style tree.

## Remaining work, in order
1. Map donor P0 hardware nodes, pinctrl, panel power and camera to
   target bindings and drivers; compare reserved memory against the
   actual booting 5.4 image and firmware.
2. Resolve SoC revision matching for P0 v2 versus v2.1.
3. Carry forward actual board-specific differences for P1, P2 and MP.
4. Build and validate all DTBs; verify bootloader selection and packaging.
5. Test on hardware; a successful build alone does not establish boot.

Current target sdm845-xiaomi-beryllium.dts declares board ID 69 0.
No five-variant boot validation has been performed.

## Panel binding review (2026-12-21)
- Tianma: tianma,fhd-video matches the NT36672A driver; the fragment
  enables CONFIG_DRM_PANEL_NOVATEK_NT36672A=y.
- EBBG: the experimental overlay uses ebbg,ft8719, matching the EBBG
  driver and its vddio/vddpos/vddneg supply names. The fragment enables
  CONFIG_DRM_PANEL_EBBG_FT8719=y. This is a source-level match only.
- EBBG is not automatically selected by board ID. The fitted panel
  must be established independently before using the overlay.
- The touch include selects beryllium_ts_irq_active; reset remains a
  GPIO consumer. The common DTS also defines a separate IRQ state.
- Unresolved: bootloader DTB selection, board-specific differences,
  panel initialization on hardware, and the blinking POCO logo.
