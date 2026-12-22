# SDM845 GPUCC / GFXCC Port Audit

Date: 2026-12-22
Target: SynThink 5.15 / Xiaomi POCO F1 (Beryllium)
Donor inspected: SynThinkV1 5.4

## 5.15 baseline

The 5.15 `drivers/clk/qcom/gpucc-sdm845.c` is the upstream-style GPUCC provider. It registers the CXO, CX GMU, GMU source and PLL1 clocks, configures PLL1, programs the GMU wake/sleep fields and registers the CX/GX power domains.

The current 5.15 SDM845 device tree exposes this provider through `qcom,sdm845-gpucc` at `0x05090000`.

## Donor-only additions found

The 5.4 donor replaces this with a substantially downstream-specific implementation:

- A second GFXCC provider is registered against the same physical GPUCC register window (`0x05090000`, size `0x9000`).
- The donor adds additional PLLs, RCGs and GPU GFX3D clock outputs, with separate GPU OPP integration.
- It depends on the downstream `vdd-level-sdm845.h` voltage-corner framework and additional regulator supplies / OPP handles.
- The donor device tree describes both GPUCC and GFXCC nodes at the same register base and adds GPU-specific OPP handles.

These are not a self-contained source-file transplant. In particular, registering two independent clock providers on one MMIO range without reproducing the donor's ownership, sequencing, voltage voting and consumer DT contract risks conflicting register ownership or incorrect GPU voltage/frequency transitions.

## Decision

Do not copy the donor GPUCC/GFXCC driver or add a second provider to the Beryllium 5.15 tree as a quick fix.

A valid port requires, as one coordinated change:
1. Identify the exact Beryllium GPU driver clock IDs and OPP consumer contract.
2. Port or replace the donor voltage-corner voting framework using APIs present in 5.15.
3. Define a single, unambiguous owner for the shared GPUCC register range.
4. Port the required clock/reset descriptors and device-tree supplies/OPP links.
5. Build-test the provider and verify clock registration / voltage transitions on hardware before enabling higher GPU rates.

Until those requirements are met, retain the existing 5.15 GPUCC provider and do not advertise donor GFXCC functionality as ported.

## Validation boundary

This is a source comparison and risk assessment only. It does not prove GPU performance or stability on a physical Beryllium device.
