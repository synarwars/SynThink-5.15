# NT36672A display review

Scope: target drivers/gpu/drm/panel/panel-novatek-nt36672a.c and staged 5.4 donor panel references. This is source inspection, not a hardware test.

## Observed in target
- The driver uses DRM panel and MIPI DSI APIs, with vddio, vddpos and vddneg bulk supplies and a reset GPIO.
- Initialization is split into two command arrays around sleep-out and display-on. The helper sends one parameter byte per DCS write; arbitrary downstream command packets cannot be copied verbatim.
- The prepare path enables supplies and performs a reset sequence. The error path currently sets reset low and returns; review regulator balancing on failures before changing it.
- The mode is provided by a panel descriptor, not inferred from the donor DTSI.

## Remaining work
- Compare donor panel command lengths, ordering, delays, timings, lane count and power/reset polarity against the target driver and board wiring.
- Confirm compatible strings and actual board/panel selection in the compiled DTB; staged references are not active drivers.
- EBBG/FT8719 requires separate compatibility review; do not assume the Tianma initialization applies.
- Validate panel power sequencing and backlight on hardware before declaring display working.
- No physical boot, display or touch pass is established by this review.
