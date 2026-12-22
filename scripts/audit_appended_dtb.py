#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Validate gzip Image followed by the complete ordered Beryllium DTB matrix."""
import argparse
import struct
import zlib
from pathlib import Path

MAGIC = 0xD00DFEED
EXPECTED = [
    ((60, 0), (321, 0x20000)),
    ((60, 0), (321, 0x20001)),
    ((61, 0), (321, 0x20001)),
    ((62, 0), (321, 0x20001)),
    ((69, 0), (321, 0x20001)),
]

def parse_fdt(blob):
    if len(blob) < 40:
        raise ValueError("truncated FDT header")
    h = struct.unpack(">10I", blob[:40])
    magic, total, off_struct, off_strings = h[:4]
    size_strings, size_struct = h[8], h[9]
    if magic != MAGIC or total < 40 or total > len(blob):
        raise ValueError("invalid FDT header/size")
    if off_struct + size_struct > total or off_strings + size_strings > total:
        raise ValueError("FDT block outside totalsize")
    st = blob[off_struct:off_struct+size_struct]
    strings = blob[off_strings:off_strings+size_strings]
    pos, depth, root = 0, 0, {}
    while pos + 4 <= len(st):
        token = struct.unpack_from(">I", st, pos)[0]
        pos += 4
        if token == 1:
            end = st.find(b"\0", pos)
            if end < 0: raise ValueError("unterminated node name")
            pos = (end + 4) & ~3
            depth += 1
        elif token == 2:
            depth -= 1
        elif token == 3:
            length, nameoff = struct.unpack_from(">II", st, pos)
            pos += 8
            if nameoff >= len(strings): raise ValueError("bad property name offset")
            end = strings.find(b"\0", nameoff)
            if end < 0: raise ValueError("unterminated property name")
            value = st[pos:pos+length]
            if len(value) != length: raise ValueError("truncated property")
            if depth == 1: root[strings[nameoff:end].decode()] = value
            pos = (pos + length + 3) & ~3
        elif token == 4:
            continue
        elif token == 9:
            break
        else:
            raise ValueError(f"unknown FDT token {token}")
    def cells(name):
        value = root.get(name, b"")
        if len(value) % 4: raise ValueError(f"invalid {name}")
        return tuple(struct.unpack(">" + "I" * (len(value)//4), value))
    return total, cells("qcom,board-id"), cells("qcom,msm-id"), root

def audit(path):
    data = Path(path).read_bytes()
    gz = zlib.decompressobj(16 + zlib.MAX_WBITS)
    gz.decompress(data)
    if not gz.eof: raise ValueError("gzip kernel stream did not terminate")
    tail, offset, found = gz.unused_data, 0, []
    while offset < len(tail):
        if len(tail)-offset < 40 or struct.unpack_from(">I", tail, offset)[0] != MAGIC:
            raise ValueError(f"non-FDT bytes at appended offset {offset}")
        total, board, msm, root = parse_fdt(tail[offset:])
        model = root.get("model", b"").split(b"\0", 1)[0].decode("utf-8", "replace")
        found.append((board, msm, model))
        offset += total
    actual = [(b, m) for b, m, _ in found]
    if actual != EXPECTED:
        raise ValueError(f"expected five ordered identities {EXPECTED}; found {actual}")
    print("Appended DTB audit: PASS (five FDTs, exact board/MSM identities and order)")
    for board, msm, model in found:
        print(f"  {model}: board={board}, msm={msm}")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image", type=Path)
    a = p.parse_args()
    try:
        audit(a.image)
    except (OSError, ValueError, struct.error, zlib.error) as exc:
        p.exit(1, f"DTB audit: FAIL: {exc}\n")
