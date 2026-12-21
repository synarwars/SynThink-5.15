# Beryllium board port findings

## Donor comparison (5.4)

Reference: https://github.com/synarwars/SynThinkV1-5.4/tree/main/arch/arm64/boot/dts/xiaomi/beryllium

The donor P0 v2 and P0 v2.1 DTS files share board-id <60 0> and the
P0 board and pinctrl fragments, but include different SoC revision files.
Do not select between them using board-id alone. P1 and P2 use board IDs
<61 0> and <62 0> respectively; their board fragments include the previous
board fragment in the donor. Their top-level DTS files still select their
own pinctrl fragments. This is not evidence that their compiled DTBs are
interchangeable.

The donor P0 board fragment describes both Tianma/Novatek and EBBG/FocalTech
hardware. The default DSI panel reference is Tianma. The downstream
panel and touchscreen bindings are not directly interchangeable with the
5.15 bindings. Check the panel selection mechanism and driver bindings
before adding an EBBG variant.

## Port status

- MP v2.1: partial NVT/Tianma DTB; existing CI identity and wiring checks
  do not establish that the device boots.
- P0 v2, P0 v2.1, P1 v2.1, P2 v2.1: donor source identified; not yet
  ported or boot-validated.
- EBBG/FocalTech: donor references identified; not yet ported or validated.

The board matrix is a reference inventory, not a list of supported DTBs.
Keep unported variants out of release artifacts. The current boot issue
remains unresolved; the last reported test stopped at the POCO logo.
