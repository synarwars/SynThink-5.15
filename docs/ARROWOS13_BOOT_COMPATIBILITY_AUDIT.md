# ArrowOS 13 boot compatibility and Beryllium port record

Date: 2026-12-22
Repository: `synarwars/SynThink-5.15`
Working branch: `recovery/hydra-dump-write`
Device target: Xiaomi POCO F1 (Beryllium), MP v2.1, board ID 69
ROM target: existing ArrowOS 13 environment (the ROM reports a Linux 4.9 base)
Kernel target: Linux 5.15

This document is the consolidated record of the supplied boot image analysis,
DTS/DTB findings, build/packaging changes, diagnostic limitations, and
remaining work. It deliberately distinguishes static checks from a successful
physical-device boot.

## 1. User-provided ArrowOS boot image

The supplied `boot.img` was inspected read-only. The measured image size was
67,092,480 bytes. Its Android boot header is version 1 with 4096-byte pages.
The kernel component is 22,779,258 bytes and the ramdisk is 1,364,576 bytes.
The kernel component consists of a 15,670,417-byte GZIP kernel followed by
17 concatenated flattened device tree (FDT/DTB) blobs totaling 7,108,841 bytes.

This is a critical packaging observation: the reference boot image does not
contain only a gzip kernel. Its kernel payload has appended DTBs. A package
that carries a gzip kernel and a single selected DTB is a different payload
layout from the supplied reference image, even if the bootloader may be able
to select a single DTB in some configurations. The package must therefore be
checked against the actual Beryllium bootloader/device-tree selection contract
before it is treated as boot-compatible.

## 2. DTB inventory from the reference image

The 17 FDT blobs include five Beryllium board variants and 12 Qualcomm SDM845
reference-board DTBs. The five Beryllium identities are:

| Variant | qcom,board-id | qcom,msm-id |
|---|---:|---:|
| P0 v2 | `60, 0` | `321, 0x20000` |
| P0 v2.1 | `60, 0` | `321, 0x20001` |
| P1 v2.1 | `61, 0` | `321, 0x20001` |
| P2 v2.1 | `62, 0` | `321, 0x20001` |
| MP v2.1 | `69, 0` | `321, 0x20001` |

The current main Beryllium target DTS declares MP v2.1 identity:
board ID `69, 0`, MSM ID `321, 0x20001`. This matches the MP v2.1
entry in the supplied ArrowOS image.

The source tree contains wrapper DTS files for all five variants, but those
wrappers are explicitly marked experimental. They currently inherit the
main DTS and add identity/experimental pinctrl fragments; they are not a
complete port of all revision-specific hardware differences. Do not describe
the five-board port as complete and do not advertise all five wrappers as
validated boot targets.

## 3. DTS, panel, touch, GPU and vendor compatibility findings

- Base DTS: `arch/arm64/boot/dts/qcom/sdm845-xiaomi-beryllium.dts`.
- GVO MP v2.1 panel path: the supplied ArrowOS MP v2.1 DTB selects
  `GVO FHD RM69299 CMD`. The 5.15 MP DTS now uses
  `gvo,rm69299-1080p-cmd-display` and a dedicated DRM panel driver ported
  from the owner's SynThinkV1-5.4 GVO command table (brightness/TE, exit
  sleep, display-on, reset timing and 1080x2248@60 timings). Its power rails
  now match the supplied MP v2.1 DTB: PM8998 L14 VDDIO plus the GPIO35
  active-high fixed VCI regulator; it no longer reuses the Tianma LAB/IBB
  panel rails. The upstream DSI host is configured for command mode and TE
  GPIO10. The unrelated
  Tianma NT36672A panel driver is not selected for this MP v2.1 build.
  EBBG FT8719 remains a separate experimental panel overlay.
- EBBG panel path: experimental `ebbg,ft8719` overlay and
  `panel-ebbg-ft8719.c`; the fitted panel must be identified before selecting
  this overlay. It is not safely inferred from board ID alone.
- Touch: the earlier 4.9 diagnostic log showed Novatek NT36672A using GPIO31
  and a FocalTech FT5x06 probe failing because GPIO31 was already requested.
  The 5.15 Beryllium configuration disables the unrelated FocalTech driver
  and keeps the Novatek path enabled. This is a source/config correction,
  not proof that touch works on the 5.15 build.
- GPU: the 5.15 tree does not yet contain a complete Qualcomm KGSL driver
  compatible with the legacy Android vendor userspace. DRM/MSM is not a
  drop-in replacement for the KGSL userspace ABI. This remains a significant
  graphics compatibility gap and is not yet proven to be the cause of the
  early boot loop.
- Firmware: the A630 zap firmware request path identified in the source is
  `qcom/sdm845/a630_zap.mbn`; presence of a firmware request path alone does
  not establish complete GPU/vendor compatibility.
- ION: legacy ION ABI headers were staged in the existing work, but the ION
  allocator implementation is not integrated. Do not report ION/KGSL porting
  as complete.
- Reserved memory / pstore: the supplied ArrowOS MP v2.1 DTB contains a
  `removed-dma-pool` ramdump framebuffer at `0xaf000000` (16 MiB), immediately
  followed by ramoops at `0xb0000000` (4 MiB). The 5.15 Beryllium DTS now
  mirrors both exact reservations. Ramoops keeps 256 KiB record, console and
  ftrace buffers plus a 2 MiB pmsg buffer. CI checks both ranges, verifies coverage of all 19 ArrowOS MP v2.1 reserved
  intervals (including firmware, camera, splash, ramdump and ramoops), and
  rejects overlap with any other target reserved-memory node. This enables early-boot
  diagnostics only; persistence still requires the kernel to reach ramoops
  initialization and must be confirmed on device.

## 4. Boot failure and diagnostic evidence

The observed 5.15 failure on the phone is a repeated POCO logo, brief black
screen, then return to the POCO logo. Fastboot remains reachable using the
hardware key combination. This is consistent with a reboot loop and is not
evidence of a hard brick; by itself it does not distinguish kernel panic,
watchdog reset, bootloader rejection, or early userspace failure.

The recovery logs most recently supplied identify Linux
`4.9.337-Limitless+` and machine `Xiaomi Technologies, Inc. Beryllium MP
v2.1`. Those logs were collected while running a 4.9 recovery kernel, not the
failed 5.15 kernel. They must not be represented as a 5.15 panic trace.

The user reports that the usual TWRP does not expose `/sys/fs/pstore`.
Another recovery can read pstore, but it runs Linux 4.9. Absence of pstore in
TWRP and pstore output from a 4.9 recovery do not establish what happened
inside the failed 5.15 boot. A 5.15-origin trace (pstore captured after a
failed 5.15 boot, UART/serial output, or equivalent early-boot evidence) is
still unavailable.

## 5. Repository changes recorded during this investigation

The following changes were committed to `recovery/hydra-dump-write`:

| Commit (short) | Change |
|---|---|
| `d923228` | Removed an unvalidated dynamic ramoops node from Beryllium DTS. |
| `d66b089` | Removed unsupported dynamic ramoops build assertions. |
| `2258d87` | Reverted the invalid assumption in the dynamic ramoops audit. |
| `927ea78` | Corrected legacy Android boot v0 OS-version/header-version detection in the boot image inspector. |
| `7c8fd8a` | Added an appended-DTB audit invocation to the recovery package workflow. |
| `5ccf5b5` | Added `scripts/audit_appended_dtb.py` to inspect the gzip kernel and appended FDT payload. |
| `ff33467` | Recorded the ArrowOS boot image DTB inventory and compatibility findings in the DTB port log. |
| `4463100` | Formatted the board/MSM cell identifiers in that log. |
| `e962627` | Fixed NUL-byte parsing in the appended-FDT audit script. |
| `89547a4` | Added the ArrowOS MP v2.1 ramoops reservation to the 5.15 Beryllium DTS. | Enables a known-source persistent-log region; not a boot fix by itself. |
| `7395385` | Added strict pstore/ramoops and reserved-range validation. | CI rejects missing/malformed ramoops or overlapping reserved-memory ranges. |
| `934bf59` | Added a CI assertion for `CONFIG_PSTORE_PMSG=y`. | Ensures the pmsg buffer is backed by the resolved kernel config. |
| `a6571f1` | Preserved ArrowOS MP v2.1's 16 MiB ramdump framebuffer reservation. | Keeps the adjacent `0xaf000000..0xb0000000` range reserved. |
| `6ad57ef` | Extended the DTB validator to check the ramdump framebuffer reservation too. | Both ArrowOS diagnostic ranges are checked together. |
| `9c2cab9` | Added coverage checks for all 19 ArrowOS MP v2.1 reserved-memory intervals. | Prevents the 5.15 DTB from silently freeing a ROM-reserved range.

The working workflow currently builds `Image.gz`, compiles DTBs, runs static
DTB/config audits, then creates one AnyKernel3 recovery ZIP. The package
currently concatenates the gzip kernel with the selected MP v2.1 DTB as
`Image.gz-dtb`, and uses the existing dump/write boot mechanism intended to
preserve the installed ROM ramdisk. The exact payload is now checked by
`scripts/audit_appended_dtb.py` before packaging.

Important limitation: the current script checks gzip stream termination,
parses appended FDT blobs, and requires exactly one matching board/MSM
identity. It does not prove bootloader selection behavior, full parity with
the 17-DTB source image, correct panel selection, vendor ABI compatibility,
or physical boot. It also does not convert the single-DTB package into a
17-DTB package. That choice must be validated against the actual bootloader
contract before a release is called boot-compatible.

## 6. Build and release validation status

The GitHub Actions workflow includes:
- pinned Clang 15.0.7 toolchain and checksum verification;
- BakaSU Manual Hook integration pinned to
  `8b98ae9133db451b18069e162fd888742f7d2dd3`;
- Beryllium board matrix and KGSL/ION staging checks;
- kernel configuration and LZ4/EROFS safety checks;
- DTB identity, NVT, UFS, pstore and runtime-DTB audits;
- AnyKernel3 packaging and ZIP integrity checks;
- artifact upload for kernel, DTBs, reports, modules/config and recovery ZIP.

Workflow file: `.github/workflows/build-kernel.yml`.
Appended payload audit: `scripts/audit_appended_dtb.py`.
Boot header inspector: `scripts/inspect_android_boot_v01.py`.

A workflow being queued or a source commit being accepted is not a successful
build. A successful build and ZIP integrity check are not a successful
device boot. The latest run must be checked in GitHub Actions for its actual
conclusion and uploaded artifacts before a flashable release is announced.

## 7. Required remaining engineering work

1. Confirm the bootloader's expected DTB payload and selection rules against
   the supplied ArrowOS image and the boot image format used by the known-good
   kernel. Decide whether the release must preserve the full Beryllium DTB
   table or use a correctly selected single DTB. Do not guess.
2. Validate the exact boot-image packaging and ramdisk-preservation path,
   including header/partition assumptions for this device.
3. Validate the GVO RM69299 DRM panel port against real MP v2.1 hardware,
   including DSI host mode, reset polarity, rail sequencing, TE behavior and
   brightness. Continue the remaining DTS comparison for regulators, touch,
   storage, camera/audio and board-specific pinctrl.
4. Complete or deliberately scope the legacy GPU path. The current missing
   KGSL/vendor ABI is a known compatibility gap; enabling DRM alone does not
   close it.
5. Resolve legacy ION allocator/vendor ABI requirements where required by the
   ROM's userspace.
6. Obtain 5.15-origin early-boot diagnostics through a correctly configured
   pstore/ramoops region or serial output; never interpret 4.9 recovery logs
   as 5.15 logs.
7. Rebuild with the ArrowOS-matched ramoops reservation, then attempt one
   controlled MP v2.1 boot. If it restarts, return to recovery and inspect
   `/sys/fs/pstore` for `dmesg-ramoops` / `console-ramoops` before another
   flash. If no record appears, ramoops initialization or RAM persistence is
   still unverified; do not infer a clean boot.
8. Only after the build, packaging, DTB and hardware checks pass, test the
   MP v2.1 ZIP on device and record boot-to-home, display, touch, storage,
   GPU, root and suspend results.
8. Port P0 v2, P0 v2.1, P1 v2.1 and P2 v2.1 hardware differences individually
   before claiming five-variant support.

## 8. Release decision

Current status: **engineering/investigation build only — not a confirmed
bootable release**. The reference boot image analysis and static payload
audit are recorded; MP v2.1 identity matches the reference DTB. The POCO-logo
reboot loop remains unresolved until the packaging/DTB contract, early boot,
display/vendor compatibility and actual device boot are validated.


## Build #203 result — 2026-12-22

GitHub Actions #203 passed for commit `9c2cab9d95f76feff5dca279ce8a09b8f609c9cf`. The packaged payload contains one appended FDT and the audit selected Xiaomi Pocophone F1 (board ID 69, MSM ID 321 / 0x20001). The exact packaged `Image.gz-dtb` was compared byte-for-byte with the build output and the recovery ZIP passed its integrity test. The pstore report confirms the ArrowOS ramdump and ramoops reservations and no reserved-memory overlap. These checks prove the build/package/static DTB contracts only; they do not establish a successful physical boot.

## 9. Additional runtime baseline inspection — 2026-12-22

The user inspected the currently running **Linux 4.9.337-Chimera-V4** system
from a root Termux shell. This is baseline evidence only; it is not output
from the failed 5.15 image.

Observed runtime state:

- `/sys/bus/platform/devices/b0000000.ramoops` resolves to
  `/sys/devices/platform/b0000000.ramoops`.
- The device's `driver` symlink resolves to
  `/sys/bus/platform/drivers/ramoops`; the platform device is bound to
  the ramoops driver.
- `/sys/fs/pstore` is mounted as pstore, but contains no records.
- Ramoops module parameters report `mem_address=2952790016`
  (`0xB0000000`), `mem_size=4194304` (4 MiB),
  `record_size=262144` (256 KiB), `console_size=262144`
  (256 KiB), `ftrace_size=262144` (256 KiB), and
  `pmsg_size=2097152` (2 MiB). `dump_oops=1`, `ecc=0`,
  and `mem_type=0`.
- The live device tree exposes
  `/proc/device-tree/reserved-memory/ramoops@b0000000`, with
  `compatible = "ramoops"` and `reg = <0 0xb0000000 0 0x00400000>`.
  Its record, console, ftrace, pmsg and ECC size properties are present.
- No `no-map` or `reusable` property is present on this ramoops node.
  The standard ramoops binding/example does not make `no-map` a universal
  requirement, so this observation alone is not grounds to change the node.
- The platform device's sysfs `resource` file was absent/empty, while the
  DT node and module parameters independently report the same memory window.

Interpretation:

The running 4.9 baseline has a registered ramoops device, a bound driver,
and a DT reservation whose address and size agree with the active module
parameters. The empty pstore directory means no readable record was present
at inspection time; it does not prove that persistence across a reset has
been tested. These results support keeping the existing 5.15 DT reservation
at `0xb0000000 + 4 MiB`; they do not identify the cause of the 5.15 boot loop.

The 5.15 fragment already enables `CONFIG_PSTORE`,
`CONFIG_PSTORE_CONSOLE`, `CONFIG_PSTORE_PMSG`, and
`CONFIG_PSTORE_RAM`, and the build workflow asserts those resolved
configuration values. The next useful comparison is a 5.15-origin runtime
trace after the image reaches ramoops initialization, not another change to
the known-matching memory address.

## 10. DTB payload selection remains a release blocker

Android's documented concatenated-DTB format uses the FDT `totalsize`
field to walk each blob, and the bootloader is expected to select the
appropriate DTB. The Android documentation also describes
`androidboot.dtb_idx` as the zero-based index selected from the DTB set.
The supplied ArrowOS image contains 17 concatenated FDT blobs, while the
current SynThink package contains one MP v2.1 FDT. A single-DTB payload may
be valid only if the actual Beryllium bootloader accepts and selects that
payload as expected; the CI parser proving one valid MP v2.1 FDT is not
proof of that bootloader behavior.

The currently running 4.9 system reports
`ro.boot.dtb_idx=-1347440721`. This value is not a valid non-negative
zero-based index, so it must not be interpreted as confirmation that the
bootloader selected index 0 or any particular entry. Its origin and meaning
remain unresolved.

Do not silently replace the one-DTB package with an invented 17-DTB pack.
A controlled pack-preserving build requires the original reference DTB pack
(or the original ArrowOS boot image bytes) to be available as an input, then
must replace only the MP v2.1 entry and verify every remaining FDT boundary,
board/MSM identity and payload hash. Until that input and the bootloader
selection behavior are verified, the package remains an engineering build.

## 11. Currently installed boot-partition baseline — 2026-12-22

The user supplied a read-only 64 MiB dump of the active boot partition while
the device was running the known-good `4.9.337-Chimera-V4` kernel. The dump
was inspected without modifying it.

- Partition dump size: 67,108,864 bytes (64 MiB).
- SHA-256 of the complete dump:
  `535ff601dc3c40b613a6d23f66729451e5510ed96fe9c0986c2850bf39def68e`.
- Android boot header: version 1, page size 4096.
- Header kernel component size: 16,295,881 bytes.
- Ramdisk size: 1,362,162 bytes.
- The kernel component begins with a gzip stream of 13,896,703 bytes,
  followed by exactly five concatenated FDT blobs totaling 2,399,178 bytes.
- The five FDT sizes are 479,898 bytes for the first entry and 479,820 bytes
  for each of the remaining four entries.

The active boot-partition DTB inventory is:

| Order | Variant | qcom,board-id | qcom,msm-id |
|---:|---|---:|---:|
| 0 | P0 v2 | `60, 0` | `321, 0x20000` |
| 1 | P0 v2.1 | `60, 0` | `321, 0x20001` |
| 2 | P1 v2.1 | `61, 0` | `321, 0x20001` |
| 3 | P2 v2.1 | `62, 0` | `321, 0x20001` |
| 4 | MP v2.1 | `69, 0` | `321, 0x20001` |

The four non-MP entries differ from the MP entry in root identity metadata;
the P0 v2 entry also differs in three hardware properties under the SoC
tree. This is a real five-entry DTB table, not five byte-identical copies.
The installed image's five-entry inventory is distinct from the separately
supplied ArrowOS reference image's 17-entry inventory documented above.

The active partition is a stronger reference for the currently booting
device than an older ROM download, but it is still a Linux 4.9 image. It
does not prove that the 5.15 bootloader path accepts a one-entry payload.
The current workflow still packages one MP v2.1 DTB. The one-entry payload
must remain classified as an engineering build until bootloader selection
behavior is established. Do not blindly copy the 4.9 DTBs into the 5.15
kernel: they describe a different kernel/device-tree source and are not
validated against the 5.15 drivers or bindings.

The reported runtime value `ro.boot.dtb_idx=-1347440721` remains unresolved;
it must not be treated as a valid zero-based index. The boot dump and its
hash are diagnostic evidence only and are not committed to the repository.

