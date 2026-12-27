#!/usr/bin/env python3
"""Validate entry.png (one wordless image) and copy it to the output dir.

Entry for make.fun bounty:
  One Image: The Cat Who Definitely Didn't Touch the Sofa
  slug: u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a

Validation (stdlib only):
  * PNG signature
  * first chunk is IHDR, width == height == 1024
  * file size <= 1 MiB
  * whole PNG: every chunk well-formed (length + CRC32), ends with IEND,
    no trailing bytes
Then copies the file to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output/entry.png).
"""
import os
import shutil
import struct
import sys
import zlib
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1024 * 1024  # 1 MiB


def validate_png(data: bytes) -> tuple[int, int]:
    """Validate PNG bytes; return (width, height). Raise ValueError if bad."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over 1 MiB ({MAX_BYTES})")
    if len(data) < len(PNG_SIGNATURE) + 8:
        raise ValueError("entry.png is too short to be a PNG")
    if data[: len(PNG_SIGNATURE)] != PNG_SIGNATURE:
        raise ValueError("entry.png does not start with the PNG signature")

    offset = len(PNG_SIGNATURE)
    width = height = None
    seen_iend = False
    first = True
    while offset < len(data):
        if offset + 8 > len(data):
            raise ValueError("truncated chunk header")
        (length,) = struct.unpack(">I", data[offset : offset + 4])
        chunk_type = data[offset + 4 : offset + 8]
        chunk_end = offset + 8 + length + 4  # header + data + CRC
        if chunk_end > len(data):
            raise ValueError(f"chunk {chunk_type!r} overruns end of file")
        chunk_data = data[offset + 8 : offset + 8 + length]
        (stored_crc,) = struct.unpack(">I", data[offset + 8 + length : chunk_end])
        if zlib.crc32(chunk_type + chunk_data) & 0xFFFFFFFF != stored_crc:
            raise ValueError(f"CRC mismatch in chunk {chunk_type!r}")
        if first:
            if chunk_type != b"IHDR" or length != 13:
                raise ValueError("first chunk must be a 13-byte IHDR")
            width, height = struct.unpack(">II", chunk_data[:8])
            first = False
        if chunk_type == b"IEND":
            seen_iend = True
            offset = chunk_end
            break
        offset = chunk_end

    if not seen_iend:
        raise ValueError("no IEND chunk: PNG is incomplete")
    if offset != len(data):
        raise ValueError("trailing bytes after IEND")
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(
            f"entry.png is {width}x{height}, expected "
            f"{EXPECTED_SIZE[0]}x{EXPECTED_SIZE[1]}"
        )
    return width, height


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        print(f"error: {source} not found", file=sys.stderr)
        return 1
    data = source.read_bytes()
    try:
        width, height = validate_png(data)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / "entry.png"
    shutil.copyfile(source, destination)
    print(
        f"OK: entry.png {width}x{height}, {len(data)} bytes "
        f"(<= {MAX_BYTES}) -> {destination}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
