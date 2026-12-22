# Beryllium Linux 5.15 hardware-port audit

This audit compares the Beryllium downstream SDM845 v2/v2.1 donor DTS files in
`synarwars/SynThinkV1-5.4` with the current mainline-style Linux 5.15 tree.
The donor is a reference, not a drop-in source.

## Verified compatibility findings

| Donor delta | Linux 5.15 finding | Port decision |
| --- | --- | --- |
| `qcom,pdc-ranges = <0 480 94>, <94 609 15>, <115 630 7>` | The same ranges are already present on `pdc_intc` in `sdm845.dtsi`. | No change needed. |
| Remove `qcom,enable-ahb-bus-workaround` for v2.1 | The property is absent from the current 5.15 `spmi_bus` node. | No-op; do not add a cosmetic override. |
| Remove `qcom,no-asid-retention` for v2.1 | The property is absent from the current 5.15 `apps_smmu` node. | No-op; do not add a cosmetic override. |
| Remove `qcom,sdr104-wa` on SDHC2 for v2 | The property is absent from the current 5.15 SDHC2 node. | No-op; do not add a cosmetic override. |
| TLMM compatible `qcom,sdm845-pinctrl-v2` | The 5.15 driver match table contains `qcom,sdm845-pinctrl`, not the downstream v2 string. | Keep the mainline compatible until a matching driver is ported and tested. |
| GCC v2/v2.1 QUPv3 and UFS rates | The 5.15 GCC tables already contain the donor v2 rates (QUPv3 through 128 MHz and UFS card AXI through 240 MHz); the 5.15 clock framework does not use the donor's downstream VDD-rate framework. | No duplicate frequency-table port is needed. The v2/v2.1 compatible match and PCIe TBU policy are handled by the GCC driver commit; retain hardware validation as a separate gate. |
| Downstream v2 PCIe PHY register sequence and GPU/clock overrides | These depend on downstream device/clock implementations and are not a self-contained DTS-only change. | Hold for driver-aware port and hardware validation. |
| Downstream TLMM direct-connect wake routing | The donor `pinctrl-msm.h` / `pinctrl-sdm845.c` use `dir_conn_reg`, `dir_conn_en_bit` and SoC `dir_conn` data; these fields and the associated core handling are absent from the 5.15 pinctrl core. | A compatible-string alias alone is unsafe. Port the direct-connect register model and wake-IRQ handling into the 5.15 pinctrl core first. |

## Board variant source structure

The donor board fragments are cumulative: P1 includes P0, P2 includes P1,
and MP includes P2. The donor P0 v2 DTS selects the SDM845 v2 SoC description;
P0 v2.1, P1 v2.1, P2 v2.1 and MP v2.1 select v2.1. Their board/MSM identity
values are distinct as recorded in `beryllium-board-matrix.json`.

The current 5.15 payload correctly carries all five bootloader identities,
but the four wrapper DTBs still inherit the MP v2.1 hardware baseline. This
is not equivalent to five independently ported hardware descriptions.

## Safe next implementation gates

1. Keep the five-DTB identity and packaging contract intact.
2. Keep the GCC v2/v2.1 match and PCIe TBU handling aligned with the donor; the
   5.15 QUPv3/UFS frequency tables already include the required v2 rates.
3. Port the TLMM direct-connect register model and wake-IRQ handling into the
   5.15 pinctrl core before using the downstream TLMM compatible.
4. Port PCIe, GPU and other downstream register overrides only alongside the
   corresponding driver support.
5. Build all five DTBs, inspect the flattened trees, then validate each board
   revision on hardware before removing the engineering/unvalidated label.

No hardware boot claim is made by this audit.
