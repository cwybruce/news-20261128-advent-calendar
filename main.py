#!/usr/bin/env python3
"""Entrypoint for the news-image-20261127 entry.

Copies the pre-rendered entry.png (drawn at build time by
draw_calendar.py) to $MAKEFUN_OUTPUT_DIR/entry.png.

Pure standard library: no third-party imports, no network access.
Deterministic: the output is a byte-for-byte copy of the shipped PNG,
so repeated runs produce identical files.
"""
import os
import struct
import sys
import zlib

MAX_BYTES = 1048576
MAX_DIM = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def validate_png(data):
    """Check the PNG magic, size cap, IHDR dimensions and every chunk's
    CRC, so a truncated or corrupt file is never shipped as a whole PNG."""
    if len(data) > MAX_BYTES:
        raise ValueError("entry.png exceeds 1 MiB: %d bytes" % len(data))
    if not data.startswith(PNG_MAGIC):
        raise ValueError("entry.png is not a PNG file")
    if len(data) < 33:
        raise ValueError("entry.png is too short to hold an IHDR chunk")
    length, chunk_type = struct.unpack(">I4s", data[8:16])
    if chunk_type != b"IHDR" or length != 13:
        raise ValueError("entry.png has no valid IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError(
            "entry.png is %dx%d, over the 1024x1024 limit" % (width, height)
        )
    # Walk every chunk, verifying its CRC and that the file ends in IEND.
    pos = 8
    seen_iend = False
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("entry.png ends mid-chunk")
        clen, ctype = struct.unpack(">I4s", data[pos:pos + 8])
        end = pos + 12 + clen
        if end > len(data):
            raise ValueError("entry.png chunk %r is truncated" % ctype)
        stored_crc, = struct.unpack(">I", data[pos + 8 + clen: end])
        actual_crc = zlib.crc32(ctype)
        actual_crc = zlib.crc32(data[pos + 8: pos + 8 + clen], actual_crc)
        if stored_crc != (actual_crc & 0xFFFFFFFF):
            raise ValueError("entry.png chunk %r fails its CRC" % ctype)
        if ctype == b"IEND":
            seen_iend = True
            if end != len(data):
                raise ValueError("entry.png has trailing bytes after IEND")
            break
        pos = end
    if not seen_iend:
        raise ValueError("entry.png has no IEND chunk")
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")

    with open(src, "rb") as fh:
        data = fh.read()
    width, height = validate_png(data)
    with open(dst, "wb") as fh:
        fh.write(data)
    print("wrote %s (%dx%d, %d bytes)" % (dst, width, height, len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
