# Known-good Beryllium boot image reference

Status: binary inspected in the 2026-12-22 work session; reference metadata and display checks are recorded here. The original image is not stored in this Git repository.

## User-provided reference

- Filename: `boot-known-good.img`
- Device: Xiaomi POCO F1 / Beryllium
- Known-good running kernel: `4.9.337-Chimera-V4`
- Role: recovery/known-good boot image that reaches the Android homescreen.
- Target: SynThink 5.15. The 4.9 recovery kernel is the reference, not the target.

## Exact image identity

- File size: 67,108,864 bytes (64 MiB; partition-sized image with zero padding after payload).
- SHA-256: `535ff601dc3c40b613a6d23f66729451e5510ed96fe9c0986c2850bf39def68e`
- Android boot magic: `ANDROID!`
- Boot header version: 1
- Page size: 4096 bytes
- Kernel payload: 16,295,881 bytes, load address `0x00008000`
- Ramdisk payload: 1,362,162 bytes, load address `0x01000000`
- Second stage: 0 bytes
- Recovery DTBO: 0 bytes
- Header size: 1648 bytes
- Kernel payload begins with gzip and contains five concatenated FDTs after the gzip stream.
- Ramdisk is gzip-compressed; decompressed cpio payload is 3,030,432 bytes.

## Appended DTB matrix in the known-good image

The five DTBs are ordered exactly as follows. Their order and board/MSM IDs match the SynThink 5.15 package matrix:

| Order | DTB model | Board ID | MSM ID / variant | DTB size |
|---:|---|---:|---|---:|
| 1 | Beryllium P0 v2 | 60 | 321 / 0x20000 | 479,898 |
| 2 | Beryllium P0 v2.1 | 60 | 321 / 0x20001 | 479,820 |
| 3 | Beryllium P1 v2.1 | 61 | 321 / 0x20001 | 479,820 |
| 4 | Beryllium P2 v2.1 | 62 | 321 / 0x20001 | 479,820 |
| 5 | Beryllium MP v2.1 | 69 | 321 / 0x20001 | 479,820 |

The user's current device identity is MP v2.1: board ID 69, MSM ID 321, variant 0x20001. Therefore the fifth DTB is the relevant baseline.

## Known-good MP v2.1 display baseline

The fifth DTB selects the Tianma NT36672A video panel and contains the legacy Qualcomm MDSS display graph:

- Panel: `tianma fhd video dsi panel`, `dsi_video_mode`, RGB888, four-lane DSI.
- Active mode: 1080 x 2246 at 60 Hz.
- Horizontal timing: front porch 40, back porch 44, sync width 20.
- Vertical timing: front porch 15, back porch 8, sync width 2.
- Reset: TLMM GPIO 6; legacy panel reset sequence is low then high.
- Logic rail: VDDIO from PM8998 LDO14 at 1.8 V.
- Positive/negative panel rails: LAB and IBB at 5.5 V.
- Backlight: PMI8998 WLED.
- DSI host: `0xae94000`; PHY: `0xae94400`.
- Bootloader splash framebuffer reservation: `0x9d400000..0x9f800000` (36 MiB). The 4.9 reference DTB has the range but does not set `no-map`; 5.15 deliberately marks it `no-map` as in the upstream Beryllium mainline DTS patch, to reserve the bootloader splash framebuffer.
- Ramdump framebuffer reservation: `0xaf000000..0xb0000000` (16 MiB, no-map).
- Ramoops reservation: `0xb0000000..0xb0400000` (4 MiB), with 256 KiB console and ftrace buffers and a 2 MiB pmsg buffer.
- Panel init command payload in the legacy DTB: 2592 bytes (288 packets).
- The 286 two-byte DCS writes are byte-for-byte and order-for-order identical to the two 5.15 driver command arrays (572 bytes; FNV-1a 64-bit `0xc8a18dfef943e3c4`).
- The two remaining legacy control commands are Display ON (`0x29`) followed by Sleep OUT (`0x11`). The 5.15 panel driver was corrected to use this same order.
- The legacy panel-off sequence is `FF24 FB01 C300 FF10 2800 1000`; the 5.15 driver had `C301` in its four-command prefix and was corrected to `C300`. The four two-byte off writes match the reference fingerprint `0xdf5f26f3a41a83fe`; CI also guards Display OFF before Sleep IN.
- The legacy reset is GPIO 6, physical low then high. The 5.15 driver uses the same active-low polarity and retains 200 ms assert/release settle delays from its AOSP bring-up; CI guards the GPIO polarity and pulse order.

The 5.15 mainline DRM panel driver uses the same active resolution and porch geometry, with a 161331 kHz DRM mode clock (derived from the 1080+40+20+44 by 2246+15+2+8 timing at 60 Hz), RGB888, four lanes, video burst/HSE, low-power command transfer, and non-continuous clock. The legacy DTB does not store an explicit pixel-clock property, so the running 4.9 `panel_info` string's trailing `147160` must not be assumed to be the DRM pixel clock without confirming that driver's field semantics.

The 4.9 reference DTB reserves the splash range but omits `no-map`; the 5.15 tree retains `no-map` deliberately. The upstream Beryllium DTS patch explicitly adds the same `0x9d400000 / 0x02400000` region with `no-map` under `reserved-memory` ([upstream patch](https://lkml.rescloud.iu.edu/2301.3/04291.html)). A separate upstream SDM845 change documents that reserving the bootloader splash framebuffer prevents an SMMU context fault ([upstream fix](https://android.googlesource.com/kernel/common/+/110e70fccce4f22b53986ae797d665ffb1950aa6)). This is therefore an intentional mainline safety difference, not a reason to remove the reservation.

CI now checks the 5.15 panel mode geometry against this known-good baseline and checks the panel/DSI supply voltages: VDDIO 1.8 V, LAB/IBB 5.5 V, DSI host 1.2 V, and DSI PHY 0.88 V. These are static source/DTB checks, not proof of runtime panel bring-up.

## Ramdisk and boot-chain observations

The ramdisk contains `fstab.qcom`, `init`, `init.tuna.rc`, and related files. Its fstab references the Beryllium bootdevice path for userdata and physical `system`, `vendor`, and `cust` partitions; boot and recovery are non-slotted. The image command line includes the Qualcomm serial console, earlycon, and `androidboot.boot_devices=soc/1d84000.ufshc`.

The 5.15 recovery installer must preserve the existing ROM ramdisk and use the single non-slotted boot partition at `/dev/block/by-name/boot`. The known-good image confirms a header-v1, 4096-byte-page boot image with a gzip kernel followed by the five-DTB matrix; CI package checks must continue validating that exact payload layout.

## What this reference proves—and does not prove

This image proves the reference boot-image layout, board selection matrix, and known-good 4.9 display wiring/timing. It does not by itself prove that SynThink 5.15 boots, nor does a successful CI build prove hardware boot. The observed 5.15 bootloop remains a hardware-validation failure until a 5.15 image reaches Android userspace on the device.

The binary itself is not committed here; only its exact SHA-256, parsed metadata, and findings are recorded. It was inspected directly from the user attachment in this work session. Do not substitute a generated image or claim that this text record is the binary.
