#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Validate gzip Image plus appended flattened device tree(s).

The Android boot image supplied for ArrowOS uses a gzip kernel followed by
raw FDT blobs inside the boot header's kernel payload. This audit checks that
the packaged kernel has that exact structure and that the selected MP v2.1
DTB carries the expected Beryllium board/MSM IDs.
"""
import argparse
import struct
import sys
import zlib
from pathlib import Path

FDT_MAGIC = 0xD00DFEED


def read_root_properties(blob):
    if len(blob) < 40:
        raise ValueError("truncated FDT header")
    fields = struct.unpack(">10I", blob[:40])
    magic, total, off_struct, off_strings, _off_rsv, _version, _last, _boot, size_strings, size_struct = fields
    if magic != FDT_MAGIC or total < 40 or total > len(blob):
        raise ValueError("invalid FDT header/total size")
    if off_struct + size_struct > total or off_strings + size_strings > total:
        raise ValueError("FDT structure/string block outside total size")
    st = blob[off_struct:off_struct + size_struct]
    strings = blob[off_strings:off_strings + size_strings]
    pos = 0
    depth = 0
    root = {}
    while pos + 4 <= len(st):
        token = struct.unpack_from(">I", st, pos)[0]
        pos += 4
        if token == 1:  # FDT_BEGIN_NODE
            end = st.find(b"\\0", pos)
            if end < 0:
                raise ValueError("unterminated FDT node name")
            pos = (end + 4) & ~3
            depth += 1
        elif token == 2:  # FDT_END_NODE
            depth -= 1
        elif token == 3:  # FDT_PROP
            if pos + 8 > len(st):
                raise ValueError("truncated FDT property")
            length, nameoff = struct.unpack_from(">II", st, pos)
            pos += 8
            if nameoff >= len(strings):
                raise ValueError("invalid FDT property name offset")
            end = strings.find(b"\\0", nameoff)
            if end < 0:
                raise ValueError("unterminated FDT property name")
            name = strings[nameoff:end].decode("ascii", "replace")
            value = st[pos:pos + length]
            if len(value) != length:
                raise ValueError("truncated FDT property value")
            pos = (pos + length + 3) & ~3
            if depth == 1:
                root[name] = value
        elif token == 4:  # FDT_NOP
            continue
        elif token == 9:  # FDT_END
            break
        else:
            raise ValueError(f"unknown FDT token {token}")
    return total, root


def cells(value, name):
    if len(value) % 4:
        raise ValueError(f"{name} is not a whole number of cells")
    return list(struct.unpack(">" + "I" * (len(value) // 4), value))


def audit(path, expected_board, expected_msm):
    payload = Path(path).read_bytes()
    dec = zlib.decompressobj(16 + zlib.MAX_WBITS)
    dec.decompress(payload)
    if not dec.eof:
        raise ValueError("gzip kernel stream did not reach end-of-stream")
    dtbs = dec.unused_data
    if not dtbs.startswith(struct.pack(">I", FDT_MAGIC)):
        raise ValueError("gzip kernel is not immediately followed by an FDT")
    offset = 0
    found = []
    while offset < len(dtbs):
        if len(dtbs) - offset < 40 or struct.unpack_from(">I", dtbs, offset)[0] != FDT_MAGIC:
            raise ValueError(f"non-FDT bytes after appended DTB at offset {offset}")
        total, root = read_root_properties(dtbs[offset:])
        board = cells(root.get("qcom,board-id", b""), "qcom,board-id")
        msm = cells(root.get("qcom,msm-id", b""), "qcom,msm-id")
        model = root.get("model", b"").split(b"\\0", 1)[0].decode("utf-8", "replace")
        found.append((model, board, msm, total))
        offset += total
    matches = [item for item in found if item[1] == expected_board and item[2] == expected_msm]
    if len(matches) != 1:
        raise ValueError(f"expected exactly one matching board DTB {expected_board}/{expected_msm}; found {len(matches)}")
    print(f"Appended DTB audit: PASS ({len(found)} FDT blob(s)); selected {matches[0][0]} board={matches[0][1]} msm={matches[0][2]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path, help="gzip Image with appended DTB payload")
    parser.add_argument("--board-id", nargs=2, type=lambda x: int(x, 0), default=[69, 0])
    parser.add_argument("--msm-id", nargs=2, type=lambda x: int(x, 0), default=[321, 0x20001])
    args = parser.parse_args()
    try:
        audit(args.image, args.board_id, args.msm_id)
    except (OSError, ValueError, struct.error, zlib.error) as exc:
        parser.exit(1, f"DTB audit: FAIL: {exc}\\n")
