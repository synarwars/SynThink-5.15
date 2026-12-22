# Beryllium SDM845 TLMM Direct-Connect Audit

Date: 2026-12-22
Target: SynThink 5.15 / Xiaomi POCO F1 (Beryllium)
Donor inspected: SynThinkV1 5.4

## Result

Do **not** transplant the donor's generic TLMM direct-connect implementation into the Beryllium 5.15 tree as a presumed fix. The inspected SDM845 platform data does not configure any usable direct-connect GPIO/GIC routes.

Evidence:

- The 5.15 SDM845 TLMM node in `arch/arm64/boot/dts/qcom/sdm845.dtsi` declares exactly one interrupt: `GIC_SPI 208 IRQ_TYPE_LEVEL_HIGH`. It has no additional direct-connect interrupt resources or names.
- The 5.15 `pinctrl-sdm845.c` matches `qcom,sdm845-pinctrl`, and the common driver uses the regular TLMM GPIO IRQ domain.
- The 5.4 donor's `pinctrl-sdm845.c` defines `sdm845_dir_conn` as nine entries, each `{ -1, 0 }`. No GPIO is assigned to a direct GIC IRQ in that SDM845 table.
- The donor's common `pinctrl-msm.c` direct-connect code is generic infrastructure for SoCs whose platform data supplies valid GPIO-to-GIC mappings and whose DT supplies the corresponding extra IRQ resources. That prerequisite is not present in the inspected Beryllium SDM845 configuration.

## Decision

- Keep the existing SDM845 TLMM compatible and normal GPIO/PDC wake IRQ mapping unchanged.
- Do not add the donor's `dir_conn` fields, extra IRQ parsing, or direct-connect IRQ handler to Beryllium 5.15 without actual board-specific route data.
- Treat direct-connect support as **not applicable / not configured for this SDM845 board data**, rather than as an outstanding functional port gap.
- Re-open this item only if a Beryllium board source or verified device-tree dump provides non-empty direct-connect GPIO/GIC mappings and matching TLMM interrupt resources.

## Validation boundary

This is a source-level audit only. It does not establish hardware boot or wakeup behavior. The existing PDC wakeirq map remains a separate mechanism and must not be conflated with TLMM direct-connect IRQ routing.
