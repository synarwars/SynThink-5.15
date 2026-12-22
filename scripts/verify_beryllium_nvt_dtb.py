#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Validate the compiled MP v2.1 Beryllium NVT touch and Tianma NT36672A panel wiring."""

import argparse
import re
import struct
import sys
from pathlib import Path


FDT_MAGIC = 0xD00DFEED
FDT_BEGIN_NODE = 1
FDT_END_NODE = 2
FDT_PROP = 3
FDT_NOP = 4
FDT_END = 9


def fail(message):
    raise SystemExit(f"DTB validation failed: {message}")


def c_string(data, offset):
    end = data.find(b"\0", offset)
    if end < 0:
        fail("unterminated string-table entry")
    return data[offset:end].decode("ascii")


def parse_dtb(blob):
    if len(blob) < 40:
        fail("file is shorter than an FDT header")
    header = struct.unpack(">10I", blob[:40])
    magic, total, off_struct, off_strings, off_rsv, version, last_comp, boot_cpu, size_strings, size_struct = header
    if magic != FDT_MAGIC:
        fail(f"bad FDT magic 0x{magic:08x}")
    if total > len(blob) or total < 40:
        fail(f"invalid FDT total size {total}")
    if off_struct < 40 or off_strings < 40 or off_rsv < 40:
        fail("FDT block offset overlaps header")
    if off_struct % 4 or off_rsv % 8:
        fail("misaligned FDT structure or reservation block")
    if off_struct + size_struct > total or off_strings + size_strings > total:
        fail("FDT structure/string blocks exceed totalsize")
    if not (off_struct + size_struct <= off_strings or off_strings + size_strings <= off_struct):
        fail("FDT structure and strings blocks overlap")
    if version < 17 or last_comp > 17:
        fail("unsupported FDT version")
    strings = blob[off_strings:off_strings + size_strings]
    structure = blob[off_struct:off_struct + size_struct]

    nodes = {}
    stack = []
    pos = 0
    while pos + 4 <= len(structure):
        token = struct.unpack_from(">I", structure, pos)[0]
        pos += 4
        if token == FDT_BEGIN_NODE:
            end = structure.find(b"\0", pos)
            if end < 0:
                fail("unterminated node name")
            name = structure[pos:end].decode("ascii")
            pos = (end + 4) & ~3
            stack.append(name)
            path = "/" + "/".join(part for part in stack if part)
            if path in nodes:
                fail(f"duplicate node path {path}")
            nodes[path] = {}
        elif token == FDT_END_NODE:
            if not stack:
                fail("unbalanced END_NODE token")
            stack.pop()
        elif token == FDT_PROP:
            if pos + 8 > len(structure) or not stack:
                fail("truncated property header or property outside a node")
            length, name_offset = struct.unpack_from(">II", structure, pos)
            pos += 8
            if pos + length > len(structure):
                fail("property extends beyond structure block")
            value = structure[pos:pos + length]
            pos = (pos + length + 3) & ~3
            if name_offset >= len(strings):
                fail("property name offset outside string table")
            name = c_string(strings, name_offset)
            path = "/" + "/".join(part for part in stack if part)
            if name in nodes[path]:
                fail(f"duplicate property {path}:{name}")
            nodes[path][name] = value
        elif token == FDT_NOP:
            continue
        elif token == FDT_END:
            if stack:
                fail("FDT_END reached with unclosed nodes")
            return nodes
        else:
            fail(f"unknown FDT structure token {token}")
    fail("missing FDT_END token")


def cells(value, label):
    if len(value) % 4:
        fail(f"{label} is not a whole number of 32-bit cells")
    return list(struct.unpack(">" + "I" * (len(value) // 4), value))


def strings(value):
    return [part.decode("ascii") for part in value.rstrip(b"\0").split(b"\0")]


def require(condition, message):
    if not condition:
        fail(message)


def phandle_index(nodes):
    result = {}
    for path, node in nodes.items():
        values = []
        for prop in ("phandle", "linux,phandle"):
            if prop in node:
                value = cells(node[prop], f"{path}:{prop}")
                require(len(value) == 1 and value[0] not in (0, 0xffffffff), f"{path}: invalid {prop}")
                values.append(value[0])
        if values:
            require(len(set(values)) == 1, f"{path}: inconsistent phandle aliases")
            handle = values[0]
            require(handle not in result, f"duplicate phandle {handle:#x}")
            result[handle] = path
    return result


def require_enabled(nodes, path):
    while True:
        status = nodes[path].get("status")
        require(status is None or strings(status) in (["okay"], ["ok"]), f"{path}: disabled or invalid status")
        if path == "/":
            break
        path = path.rsplit("/", 1)[0] or "/"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-board-identity", action="store_true", help="validate shared hardware wiring while checking identity separately")
    parser.add_argument("dtb", type=Path)
    args = parser.parse_args()
    nodes = parse_dtb(args.dtb.read_bytes())

    providers = phandle_index(nodes)
    root = nodes.get("/")
    require(root is not None, "root node missing")
    require(strings(root.get("compatible", b""))[:2] == ["xiaomi,beryllium", "qcom,sdm845"],
            "root compatible does not identify Xiaomi Beryllium / SDM845")
    board_id = cells(root.get("qcom,board-id", b""), "qcom,board-id")
    msm_id = cells(root.get("qcom,msm-id", b""), "qcom,msm-id")
    if not args.skip_board_identity:
        require(board_id == [69, 0], "expected MP v2.1 board-id <69 0>")
        require(msm_id == [321, 0x20001], "expected MP v2.1 msm-id <321 0x20001>")

    touch_matches = [(path, node) for path, node in nodes.items() if path.endswith("/novatek@62")]
    require(len(touch_matches) == 1, f"expected exactly one Novatek @0x62 node, found {len(touch_matches)}")
    touch_path, touch = touch_matches[0]
    require(strings(touch.get("compatible", b"")) == ["novatek,nt36672a"],
            f"{touch_path}: wrong touchscreen compatible")
    require(cells(touch.get("reg", b""), f"{touch_path}:reg") == [0x62],
            f"{touch_path}: wrong I2C address")
    require(cells(touch.get("interrupts", b""), f"{touch_path}:interrupts") == [31, 1],
            f"{touch_path}: expected IRQ GPIO 31 edge-rising")
    touch_pinctrl = cells(touch.get("pinctrl-0", b""), f"{touch_path}:pinctrl-0")
    require(len(touch_pinctrl) == 1 and touch_pinctrl[0] in providers,
            f"{touch_path}: missing or unresolved default IRQ pin state")
    touch_state = nodes[providers[touch_pinctrl[0]]]
    require(strings(touch.get("pinctrl-names", b"")) == ["default"],
            f"{touch_path}: expected default pinctrl state")
    require(strings(touch_state.get("pins", b"")) == ["gpio31"],
            f"{touch_path}: default pinctrl must select GPIO31")
    require(strings(touch_state.get("function", b"")) == ["gpio"],
            f"{touch_path}: IRQ pin must use GPIO function")
    require("input-enable" in touch_state,
            f"{touch_path}: IRQ pin must enable input")
    touch_reset = cells(touch.get("reset-gpios", b""), f"{touch_path}:reset-gpios")
    require(len(touch_reset) == 3 and touch_reset[0] != 0 and touch_reset[1:] == [32, 0],
            f"{touch_path}: expected reset GPIO 32 active-high")

    panel_matches = [(path, node) for path, node in nodes.items() if path.endswith("/panel@0")]
    panel_matches = [(path, node) for path, node in panel_matches
                     if "tianma,fhd-video" in strings(node.get("compatible", b""))]
    require(len(panel_matches) == 1, f"expected exactly one Tianma NT36672A panel, found {len(panel_matches)}")
    panel_path, panel = panel_matches[0]
    require_enabled(nodes, touch_path)
    require_enabled(nodes, panel_path)
    driver_path = Path("drivers/gpu/drm/panel/panel-novatek-nt36672a.c")
    require(driver_path.is_file(), "Tianma NT36672A panel driver source is missing")
    driver = driver_path.read_text()
    for token in ("tianma,fhd-video", "MIPI_DSI_MODE_VIDEO",
                  "MIPI_DSI_MODE_VIDEO_BURST", "MIPI_DSI_MODE_VIDEO_HSE",
                  "MIPI_DSI_CLOCK_NON_CONTINUOUS", "MIPI_DSI_MODE_LPM",
                  "MIPI_DSI_FMT_RGB888", "161331",
                  "nt36672a_panel_power_on", "tianma_fhd_video_on_cmds_1"):
        require(token in driver, f"Tianma NT36672A driver is missing required video-mode token: {token}")

    # The known-good 4.9 MP v2.1 DTB carries this exact 1080x2246@60 timing.
    # The 5.15 DRM panel driver must preserve its porch geometry and pixel clock.
    mode_match = re.search(
        r"static const struct drm_display_mode tianma_fhd_video_panel_default_mode\s*=\s*\{(.*?)\n\};",
        driver, re.S)
    require(mode_match is not None, "Tianma default DRM display mode is missing")
    mode = mode_match.group(1)
    expected_mode = {
        ".clock": r"161331",
        ".hdisplay": r"1080",
        ".hsync_start": r"1080\s*\+\s*40",
        ".hsync_end": r"1080\s*\+\s*40\s*\+\s*20",
        ".htotal": r"1080\s*\+\s*40\s*\+\s*20\s*\+\s*44",
        ".vdisplay": r"2246",
        ".vsync_start": r"2246\s*\+\s*15",
        ".vsync_end": r"2246\s*\+\s*15\s*\+\s*2",
        ".vtotal": r"2246\s*\+\s*15\s*\+\s*2\s*\+\s*8",
    }
    for field, expression in expected_mode.items():
        require(re.search(re.escape(field) + r"\s*=\s*" + expression + r"\s*,", mode),
                f"Tianma DRM mode does not match known-good 4.9 timing: {field}")
    require(re.search(r"\.lanes\s*=\s*4\s*,", driver),
            "Tianma NT36672A must use four DSI lanes")

    # All 286 two-byte panel writes must match the known-good 4.9 MP v2.1
    # DTB's ordered DCS payload exactly (FNV-1a is a compact regression guard).
    command_bytes = bytearray()
    for array_name in ("tianma_fhd_video_on_cmds_1", "tianma_fhd_video_on_cmds_2"):
        array_match = re.search(
            r"static const struct nt36672a_panel_cmd\s+" + array_name +
            r"\[\]\s*=\s*\{(.*?)\n\};", driver, re.S)
        require(array_match is not None, f"missing Tianma command array: {array_name}")
        entries = re.findall(
            r"\.data\s*=\s*\{\s*(0x[0-9a-fA-F]+)\s*,\s*(0x[0-9a-fA-F]+)\s*\}",
            array_match.group(1))
        require(bool(entries), f"empty Tianma command array: {array_name}")
        for command, parameter in entries:
            command_bytes.extend((int(command, 16), int(parameter, 16)))
    fingerprint = 14695981039346656037
    for byte in command_bytes:
        fingerprint = ((fingerprint ^ byte) * 1099511628211) & 0xffffffffffffffff
    require(len(command_bytes) == 572 and fingerprint == 0xc8a18dfef943e3c4,
            "Tianma DCS writes differ from known-good 4.9 MP v2.1 sequence")

    off_match = re.search(
        r"static const struct nt36672a_panel_cmd\s+tianma_fhd_video_off_cmds"
        r"\[\]\s*=\s*\{(.*?)\n\};", driver, re.S)
    require(off_match is not None, "Tianma panel off-command array is missing")
    off_entries = re.findall(
        r"\.data\s*=\s*\{\s*(0x[0-9a-fA-F]+)\s*,\s*(0x[0-9a-fA-F]+)\s*\}",
        off_match.group(1))
    off_bytes = bytearray()
    for command, parameter in off_entries:
        off_bytes.extend((int(command, 16), int(parameter, 16)))
    off_fingerprint = 14695981039346656037
    for byte in off_bytes:
        off_fingerprint = ((off_fingerprint ^ byte) * 1099511628211) & 0xffffffffffffffff
    require(len(off_bytes) == 8 and off_fingerprint == 0xdf5f26f3a41a83fe,
            "Tianma panel off writes differ from known-good 4.9 MP v2.1 sequence")

    power_match = re.search(
        r"static int nt36672a_panel_power_on\s*\(.*?\n\}", driver, re.S)
    require(power_match is not None, "Tianma panel power-on/reset sequence is missing")
    power_on = power_match.group(0)
    require(re.search(
        r"gpiod_set_value_cansleep\(pinfo->reset_gpio,\s*1\);\s*"
        r"msleep\(200\);\s*"
        r"gpiod_set_value_cansleep\(pinfo->reset_gpio,\s*0\);\s*"
        r"msleep\(200\);", power_on, re.S),
        "Tianma active-low reset must assert then release with the AOSP settle delays")

    prepare_match = re.search(
        r"static int nt36672a_panel_prepare\s*\(.*?\n\}", driver, re.S)
    require(prepare_match is not None, "Tianma panel prepare sequence is missing")
    prepare = prepare_match.group(0)
    display_on = prepare.find("mipi_dsi_dcs_set_display_on")
    sleep_out = prepare.find("mipi_dsi_dcs_exit_sleep_mode")
    require(0 <= display_on < sleep_out,
            "Tianma DCS control order must match known-good 0x29 then 0x11")
    require("msleep(70)" not in prepare[display_on:sleep_out],
            "unexpected delay inserted between the reference 0x29 and 0x11 commands")

    unprepare_match = re.search(
        r"static int nt36672a_panel_unprepare\s*\(.*?\n\}", driver, re.S)
    require(unprepare_match is not None, "Tianma panel unprepare sequence is missing")
    unprepare = unprepare_match.group(0)
    display_off = unprepare.find("mipi_dsi_dcs_set_display_off")
    sleep_in = unprepare.find("mipi_dsi_dcs_enter_sleep_mode")
    require(0 <= display_off < sleep_in,
            "Tianma power-off control order must be Display OFF then Sleep IN")

    for supply in ("vddio-supply", "vddpos-supply", "vddneg-supply"):
        values = cells(panel.get(supply, b""), f"{panel_path}:{supply}")
        require(len(values) == 1 and values[0] in providers, f"{panel_path}: unresolved {supply}")
        provider = providers[values[0]]
        parent = provider.rsplit("/", 1)[0] or "/"
        lab_ibb = (provider.rsplit("/", 1)[-1] in ("lab", "ibb") and
                   "qcom,pmi8998-lab-ibb" in strings(nodes[parent].get("compatible", b"")))
        rpmh = ("qcom,pm8998-rpmh-regulators" in strings(nodes[parent].get("compatible", b"")) and
                re.fullmatch(r"(?:ldo|smps|smp|lvs)\d+", provider.rsplit("/", 1)[-1]) is not None)
        require("regulator-name" in nodes[provider] or lab_ibb or rpmh,
                f"{supply}: unrecognized regulator provider")
        require_enabled(nodes, provider)
        if supply == "vddio-supply":
            minimum = cells(nodes[provider].get("regulator-min-microvolt", b""),
                            f"{provider}:regulator-min-microvolt")
            maximum = cells(nodes[provider].get("regulator-max-microvolt", b""),
                            f"{provider}:regulator-max-microvolt")
            require(minimum == [1800000] and maximum == [1800000],
                    "vddio-supply: Tianma logic rail must be fixed at 1.8 V")
        if supply in ("vddpos-supply", "vddneg-supply"):
            expected = "lab" if supply == "vddpos-supply" else "ibb"
            require(provider.rsplit("/", 1)[-1] == expected,
                    f"{supply}: expected PM8998 {expected} boost regulator")
            minimum = cells(nodes[provider].get("regulator-min-microvolt", b""),
                            f"{provider}:regulator-min-microvolt")
            maximum = cells(nodes[provider].get("regulator-max-microvolt", b""),
                            f"{provider}:regulator-max-microvolt")
            require(minimum == [5500000] and maximum == [5500000],
                    f"{supply}: panel boost rail must be fixed at 5.5 V")
        print(f"{supply}: {provider}")
    backlight = cells(panel.get("backlight", b""), f"{panel_path}:backlight")
    require(len(backlight) == 1 and backlight[0] in providers,
            f"{panel_path}: unresolved backlight")
    backlight_path = providers[backlight[0]]
    require_enabled(nodes, backlight_path)
    endpoints = [path for path in nodes
                 if path.startswith(panel_path + "/port/")
                 and path.rsplit("/", 1)[-1].startswith("endpoint")]
    require(len(endpoints) == 1, f"{panel_path}: expected one display endpoint")
    endpoint = endpoints[0]
    remote = cells(nodes[endpoint].get("remote-endpoint", b""),
                   f"{endpoint}:remote-endpoint")
    require(len(remote) == 1 and remote[0] in providers,
            f"{endpoint}: unresolved remote endpoint")
    remote_path = providers[remote[0]]
    require_enabled(nodes, remote_path)
    local_handle = cells(nodes[endpoint].get("phandle",
                         nodes[endpoint].get("linux,phandle", b"")), endpoint)
    require(len(local_handle) == 1 and
            cells(nodes[remote_path].get("remote-endpoint", b""), remote_path) == local_handle,
            f"{endpoint}: display graph is not reciprocal")
    dsi_hosts = [(path, node) for path, node in nodes.items() if path.endswith("/dsi@ae94000") and "qcom,mdss-dsi-ctrl" in strings(node.get("compatible", b""))]
    dsi_phys = [(path, node) for path, node in nodes.items() if path.endswith("/dsi-phy@ae94400") and "qcom,dsi-phy-10nm" in strings(node.get("compatible", b""))]
    require(len(dsi_hosts) == 1, "expected one SDM845 DSI0 host at 0xae94000")
    require(len(dsi_phys) == 1, "expected one SDM845 10nm DSI PHY at 0xae94400")
    require_enabled(nodes, dsi_hosts[0][0])
    require_enabled(nodes, dsi_phys[0][0])
    for path, node, supply, expected_uv in (
            (dsi_hosts[0][0], dsi_hosts[0][1], "vdda-supply", 1200000),
            (dsi_phys[0][0], dsi_phys[0][1], "vdds-supply", 880000)):
        ref = cells(node.get(supply, b""), f"{path}:{supply}")
        require(len(ref) == 1 and ref[0] in providers, f"{path}: unresolved {supply}")
        provider = providers[ref[0]]
        require_enabled(nodes, provider)
        minimum = cells(nodes[provider].get("regulator-min-microvolt", b""),
                        f"{provider}:regulator-min-microvolt")
        maximum = cells(nodes[provider].get("regulator-max-microvolt", b""),
                        f"{provider}:regulator-max-microvolt")
        require(minimum == [expected_uv] and maximum == [expected_uv],
                f"{path}:{supply}: expected fixed {expected_uv} uV PHY/host rail")
    require(remote_path.startswith(dsi_hosts[0][0] + "/"), "panel endpoint is not connected to DSI0 host")
    print(f"display graph: {endpoint} <-> {remote_path}")
    print(f"DSI host: {dsi_hosts[0][0]} ; PHY: {dsi_phys[0][0]}")
    print(f"backlight: {backlight_path}")
    require("disp-te-gpios" not in panel,
            f"{panel_path}: video-mode Tianma panel must not require command-mode TE GPIO")
    panel_reset = cells(panel.get("reset-gpios", b""), f"{panel_path}:reset-gpios")
    require(len(panel_reset) == 3 and panel_reset[0] != 0 and panel_reset[1:] == [6, 1],
            f"{panel_path}: expected panel reset GPIO 6 active-low")
    for label, gpio in (("touch reset", touch_reset), ("panel reset", panel_reset)):
        require(gpio[0] in providers, f"{label}: unresolved GPIO controller")
        provider = providers[gpio[0]]
        require("gpio-controller" in nodes[provider], f"{label}: not a GPIO controller")
        require(cells(nodes[provider].get("#gpio-cells", b""), provider) == [2], f"{label}: expected two GPIO argument cells")
        require_enabled(nodes, provider)
    print("DTB validation: PASS")
    print(f"Board identity: board-id {board_id}, msm-id {msm_id}")
    print(f"Touch: {touch_path} — Novatek NT36672A, I2C 0x62, IRQ 31, reset 32")
    print(f"Panel: {panel_path} — Tianma NT36672A video mode, 1080x2246, reset GPIO6 active-low")


if __name__ == "__main__":
    main()
