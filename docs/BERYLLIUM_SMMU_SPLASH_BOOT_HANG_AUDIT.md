# Beryllium 5.15 SMMU / splash-screen boot-hang audit

Date: 2026-12-22
Branch: `recovery/hydra-dump-write`

## Finding

The current Beryllium DTS explicitly enables the SDM845 Apps SMMU:

```dts
&apps_smmu {
    status = "okay";
};
```

The base `sdm845.dtsi` describes this controller as
`qcom,sdm845-smmu-500`. Multiple platform clients reference it through
`iommus`; the device tree includes audio/FastRPC and other clients, and the
UFS DT verifier also checks the UFS host's IOMMU specifier. Disabling the
Apps SMMU globally is therefore not a safe generic workaround.

## Relevant Beryllium upstream history

The upstream Beryllium bring-up patch records a known issue: initializing the
SMMU can clear the mapping used by the bootloader splash framebuffer, causing
the device to hang during boot. The historical workaround was
`fastboot oem select-display-panel none`, but that workaround is reported
not to be supported by newer Beryllium bootloaders.

This is a credible candidate for the observed early black-screen / no
bootanimation symptom, but it is **not yet proven** to be the cause of the
current SynThink 5.15 failure. A display handoff failure can also hide a
system that is otherwise continuing to boot.

Reference: upstream Linux Beryllium support discussion, patch v6:
https://www.mail-archive.com/linux-kernel%40vger.kernel.org/msg2288276.html

## Linux 5.15 source re-check (2026-12-22)

The target tree already contains the important Qualcomm SMMU stream-mapping
preservation path; this is not an absent-driver-patch finding:

- `qcom_smmu_cfg_probe()` reads valid bootloader-programmed SMR entries.
- It copies each valid stream ID and mask into the driver's software state
  and marks the corresponding S2CR as BYPASS.
- The core calls `arm_smmu_device_cfg_probe()` before
  `arm_smmu_device_reset()`, allowing the reset path to restore the
  captured stream state rather than blindly losing the bootloader mapping.
- The Beryllium DTS keeps `apps_smmu` enabled and reserves the splash range
  `0x9d400000..0x9f800000` with `no-map`.

This matches the upstream Qualcomm SMMU mechanism added to preserve
bootloader-programmed stream mappings. Therefore, do **not** blindly import
that patch again or disable SMMU. The remaining uncertainty is whether the
actual bootloader's display stream mapping/range is compatible with the
runtime DT and whether a separate SMMU/SCM/display failure occurs on this
device.

A new CI source guard, `scripts/verify_beryllium_smmu_handoff.py`, checks
these invariants and is wired into `.github/workflows/build-kernel.yml`.
It is a regression guard, not runtime validation or a fix for the observed
bootloop.

## Current tree checks

- Main DTS enables `apps_smmu`.
- Main DTS reserves the bootloader splash framebuffer at
  `0x9d400000..0x9f800000` with `no-map`.
- The ramoops window is reserved separately at
  `0xb0000000..0xb0400000`.
- CI runs the runtime-DTB inventory and checks reserved-memory overlap.
- CI checks UFS host, PHY, clocks, resets, IOMMU references, and regulator
  providers. These are static DT checks, not runtime proof.

## Safe next steps

1. Do not disable `apps_smmu` wholesale: that can break IOMMU-backed clients
   including storage, GPU, and remote processors.
2. Preserve the current splash reservation until the bootloader's memory
   handoff and the SMMU driver's first-stage behavior are understood.
3. On the next failed boot, collect pstore/ramoops records. If pstore remains
   empty, use an early UART/bootloader trace or a known-good kernel's runtime
   DT and boot log to distinguish an SMMU probe hang from a display-only
   handoff failure.
4. Only implement a targeted SMMU/splash workaround after the exact SDM845
   driver behavior and the device's bootloader generation are verified.

## Conclusion

SMMU/splash handoff remains a high-priority diagnostic item, but the
upstream stream-mapping preservation mechanism is already present in the
5.15 source. A CI guard now protects that implementation and the splash
reservation from accidental regression. No speculative global SMMU disable
or framebuffer-address change is made. Runtime boot validation is still
required.
