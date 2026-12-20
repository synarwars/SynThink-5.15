#!/usr/bin/env python3
"""Compare two Android v0/v1 boot image layouts without modifying either."""
import argparse
import json
from pathlib import Path
from inspect_android_boot_v01 import inspect


def compare(reference, candidate):
    a, b = inspect(reference), inspect(candidate)
    fields = {}
    for key in ("header_version", "page_size", "load_addresses", "board_name", "cmdline", "recovery_dtbo"):
        fields[key] = {"reference": a[key], "candidate": b[key],
                       "equal": a[key] == b[key]}
    for name in ("kernel", "ramdisk", "second"):
        x, y = a["parts"][name], b["parts"][name]
        fields[name] = {"reference": x, "candidate": y,
                        "same_payload": x["sha256"] == y["sha256"]}
    return {"comparison": fields,
            "note": "Differences are not necessarily errors. This reports header fields only; it does not validate DTB, AVB, command-line semantics, or boot compatibility."}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("reference", type=Path)
    p.add_argument("candidate", type=Path)
    args = p.parse_args()
    try:
        print(json.dumps(compare(args.reference, args.candidate), indent=2))
    except (OSError, ValueError) as exc:
        p.exit(1, str(exc) + "\n")
