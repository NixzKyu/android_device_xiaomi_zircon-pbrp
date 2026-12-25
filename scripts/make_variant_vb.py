#!/usr/bin/env python3
# PBRP - Xiaomi zircon (NixzKyu)
# Copyright (C) 2026 PitchBlack Recovery Project - zircon (NixzKyu)
# SPDX-License-Identifier: Apache-2.0
import pathlib
import struct
import sys

FMT = "<8sIIIII2048sI16sIIQIIII"


def write_variant(src: pathlib.Path, dst: pathlib.Path, cmdline: str) -> None:
    raw = bytearray(src.read_bytes())
    magic, ver, *_ = struct.unpack_from(FMT, raw, 0)
    assert magic == b"VNDRBOOT" and ver == 4, f"Bad vendor_boot header: {magic!r} v{ver}"
    raw[28:28 + 2048] = cmdline.encode("utf-8").ljust(2048, b"\x00")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(raw)


def main() -> int:
    if len(sys.argv) != 6:
        print("Usage: make_variant_vb.py <src> <enforcing_out> <permissive_out> <enforcing_cmdline> <permissive_cmdline>")
        return 2
    src = pathlib.Path(sys.argv[1])
    enf_out = pathlib.Path(sys.argv[2])
    perm_out = pathlib.Path(sys.argv[3])
    enf_cmd = sys.argv[4]
    perm_cmd = sys.argv[5]
    write_variant(src, enf_out, enf_cmd)
    write_variant(src, perm_out, perm_cmd)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())