# SynThinkV1-5.4 boot-tested donor audit

Date: 2026-12-19
Repository: https://github.com/synarwars/SynThinkV1-5.4
Audited revision: c4dbc6cb205c12497d8c9810641ff560d6785fe2
Kernel release in defconfig: Linux 5.4.302
Device: Xiaomi POCO F1 / Beryllium

## Evidence classification

The user identifies this exact SynThinkV1-5.4 project as physically boot-tested on their Beryllium device. Record this as user-reported hardware validation. GitHub Actions Build #25 (run 50357417945, commit 865143d11299a74728bc1ce540824ad506f8ec5a) succeeded and uploaded flashable ZIP artifact 17255401793; this proves build and archive checks, not physical boot by itself.

## System-Ext partition map

The build script defaults to VARIANT=se. The default fstab patch patches/fstab/fstab-default.patch registers:

| Android mount | Block partition |
|---|---|
| system | /dev/block/platform/soc/1d84000.ufshc/by-name/system |
| system_ext | /dev/block/platform/soc/1d84000.ufshc/by-name/cust |
| vendor | /dev/block/platform/soc/1d84000.ufshc/by-name/vendor |

This is the known-good System-Ext mapping reference for the user's ROM family. Verify the target ROM's actual fstab and by-name table before reusing it. The kernel recovery installer writes the kernel to the A-only boot partition; it must never write to system_ext or cust.

## Display and touch topology

- P0 DTS selects dsi_tianma_fhd_nt36672a_video as qcom,dsi-default-panel.
- The same P0 DTS contains a separate dsi_ebbg_fhd_ft8719_video panel node.
- Vendor touch nodes are novatek@62 (I2C address 0x62) and focaltech@38 (I2C address 0x38).
- Source comment states NVT must be probed before FTS because a failed NVT ID probe releases shared GPIOs for FTS. Preserve this probe-order/shared-resource arbitration; do not blindly enable two drivers that both claim the same reset/IRQ resources.
- Board config enables CONFIG_TOUCHSCREEN_NT36XXX_MI845=y and CONFIG_TOUCHSCREEN_FTS_MI=y.
- NVT firmware entries identify two hardware versions and distinct firmware filenames; do not carry firmware update behavior into 5.15 without controller/project-ID allowlisting and provenance checks.

## What not to copy blindly

- The 5.4 defconfig sets CONFIG_LTO_NONE=y; it is not the requested 5.15 ThinLTO configuration.
- The 5.4 CI workflow downloads and builds LZ4 v1.11.1 as a host utility. This is not evidence that the in-kernel LZ4 code is upstream v1.11.1.
- The 5.4 tree uses legacy Qualcomm MDSS panel framework. The 5.15 target's DRM panel implementation needs an intentional port/adaptation, not a raw DTS/driver copy.
- DTS GPIO/polarity/panel timing and partition names must be checked against the exact target ROM/device DTB.

## Porting priority for SynThink-5.15

1. Use the 5.4 System-Ext fstab map as a comparison baseline, then validate cust mapping against the target ROM.
2. Compare the exact Beryllium P0/MP DTS and panel/touch nodes, retaining only the actual panel/controller pairing for the first boot image.
3. Preserve NVT-before-FTS detection and shared GPIO release semantics; implement safe FTS fallback separately.
4. Port EBBG panel support as an independent variant after the NVT/Tianma boot path is stable.
5. Keep ThinLTO and the planned 5.15 LZ4 port decisions independent from the 5.4 proven hardware baseline.
