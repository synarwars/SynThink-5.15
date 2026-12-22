# Beryllium Runtime Panel Identification

Date: 2026-12-22

## Device observation

The following values were read from the running device through:

```sh
su -c '
D=/sys/class/drm/card0-DSI-1
cat "$D/panel_info"
cat "$D/modes"
cat "$D/enabled"
cat "$D/status"
'
```

Observed output:

```text
panel_name=dsi_tianma_fhd_nt36672a_video_display
1080x2246x60x147160
enabled
connected
```

The panel identity is therefore confirmed as the Tianma NT36672A FHD+ video-mode panel. This supports selecting the Tianma panel node in the Beryllium MP v2.1 DTS. It does not identify the board revision or prove that a SynThink 5.15 image has booted; the running kernel version was not included in this capture.

## Timing discrepancy to investigate

The current SynThink 5.15 panel driver advertises a preferred mode with:

- Active area: 1080 x 2246
- Horizontal front porch / sync / back porch: 40 / 20 / 44
- Vertical front porch / sync / back porch: 15 / 2 / 8
- Driver pixel clock: 161331 kHz

The runtime DRM modes entry reports 147160 in its final field. The resolution and refresh rate agree, but the reported clock differs from the 5.15 driver's declared mode clock. Do not change the driver timing based only on this single sysfs value: first identify the running kernel and compare the complete mode timing from the known-good device kernel and the 5.15 build.

## Current conclusion

- Confirmed: active panel identity is Tianma NT36672A.
- Confirmed: DRM DSI connector is enabled and connected.
- Not yet confirmed: SynThink 5.15 boot/runtime behavior.
- Open item: explain the 147160 kHz runtime mode value versus 161331 kHz in the 5.15 panel driver before altering timing.
