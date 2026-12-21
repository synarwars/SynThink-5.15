#!/usr/bin/env python3
"""Read-only Android boot image v0/v1 header inspection (no flashing)."""
import argparse
import hashlib
import json
import struct
from pathlib import Path


def inspect(path):
    data = path.read_bytes()
    if len(data) < 44 or data[:8] != b"ANDROID!":
        raise ValueError("not an Android boot image")
    kernel, _, ramdisk, _, second, _, _, page, raw_version = struct.unpack_from("<9I", data, 8)
    # In legacy v0 headers offset 40 is os_version, not header_version.
    # Android 10 ROM images commonly store values such as 0x1a000196 here.
    # v1 explicitly stores 1 at offset 40; v0 stores os_version there.
    version = raw_version if raw_version in (0, 1) else 0
    if page < 2048 or page > 65536 or page & (page - 1):
        raise ValueError("invalid page size")
    minimum = 1632 if version == 0 else 1648
    if len(data) < minimum or page < minimum:
        raise ValueError("truncated header")
    def aligned(n):
        return (n + page - 1) // page * page
    parts = {}
    offset = page
    for name, size in (("kernel", kernel), ("ramdisk", ramdisk), ("second", second)):
        if offset + size > len(data):
            raise ValueError(name + " extends beyond image")
        part = data[offset:offset + size]
        parts[name] = {"offset": offset, "size": size,
                       "sha256": hashlib.sha256(part).hexdigest()}
        offset += aligned(size)
    if not kernel or not ramdisk:
        raise ValueError("missing kernel or ramdisk")
    # Legacy Android boot header: retain the bootloader-facing contract.
    addresses = dict(zip(("kernel", "ramdisk", "second", "tags"),
                         (struct.unpack_from("<I", data, n)[0]
                          for n in (12, 20, 28, 32))))
    name = data[48:64].split(b"\0", 1)[0].decode("ascii", "replace")
    cmdline = (data[64:576].split(b"\0", 1)[0] +
               data[608:1632].split(b"\0", 1)[0]).decode("ascii", "replace")
    recovery_dtbo = None
    if version == 1:
        dtbo_size, dtbo_offset, header_size = struct.unpack_from("<IQI", data, 1632)
        if not 1648 <= header_size <= page:
            raise ValueError("invalid v1 header size")
        if dtbo_size and (dtbo_offset < offset or dtbo_offset + dtbo_size > len(data)):
            raise ValueError("invalid recovery DTBO range")
        recovery_dtbo = {"size": dtbo_size, "offset": dtbo_offset,
                         "header_size": header_size}
        if dtbo_size:
            recovery_dtbo["sha256"] = hashlib.sha256(
                data[dtbo_offset:dtbo_offset + dtbo_size]).hexdigest()
    return {"load_addresses": addresses, "board_name": name,
            "cmdline": cmdline, "recovery_dtbo": recovery_dtbo,
            "header_version": version, "page_size": page, "image_size": len(data),
            "image_sha256": hashlib.sha256(data).hexdigest(), "parts": parts}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(inspect(args.image), indent=2))
    except (OSError, ValueError, struct.error) as exc:
        parser.exit(1, str(exc) + "\n")
