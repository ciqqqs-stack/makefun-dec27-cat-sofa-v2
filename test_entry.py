#!/usr/bin/env python3
"""Tests for entry.png and main.validate_png (stdlib unittest only)."""
import os
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import main  # noqa: E402

HERE = Path(__file__).resolve().parent
ENTRY = HERE / "entry.png"


def make_chunk(chunk_type: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)


def minimal_png(width: int, height: int) -> bytes:
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (
        main.PNG_SIGNATURE
        + make_chunk(b"IHDR", ihdr)
        + make_chunk(b"IEND", b"")
    )


class TestRealEntry(unittest.TestCase):
    def test_entry_exists_and_is_valid(self):
        self.assertTrue(ENTRY.is_file(), "entry.png missing")
        data = ENTRY.read_bytes()
        self.assertLessEqual(len(data), main.MAX_BYTES)
        self.assertEqual(main.validate_png(data), (1024, 1024))

    def test_main_copies_to_output_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, MAKEFUN_OUTPUT_DIR=tmp)
            result = subprocess.run(
                [sys.executable, str(HERE / "main.py")],
                capture_output=True, text=True, env=env,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            copied = Path(tmp) / "entry.png"
            self.assertTrue(copied.is_file())
            self.assertEqual(copied.read_bytes(), ENTRY.read_bytes())


class TestValidationRejects(unittest.TestCase):
    def test_bad_signature(self):
        with self.assertRaises(ValueError):
            main.validate_png(b"not a png at all........")

    def test_wrong_dimensions(self):
        with self.assertRaises(ValueError):
            main.validate_png(minimal_png(512, 512))

    def test_over_one_mib(self):
        with self.assertRaises(ValueError):
            main.validate_png(main.PNG_SIGNATURE + b"\x00" * main.MAX_BYTES)

    def test_truncated_no_iend(self):
        data = minimal_png(1024, 1024)[:-12]  # drop IEND chunk
        with self.assertRaises(ValueError):
            main.validate_png(data)

    def test_trailing_bytes_after_iend(self):
        with self.assertRaises(ValueError):
            main.validate_png(minimal_png(1024, 1024) + b"junk")

    def test_bad_crc(self):
        data = bytearray(minimal_png(1024, 1024))
        data[20] ^= 0xFF  # corrupt IHDR data -> CRC mismatch
        with self.assertRaises(ValueError):
            main.validate_png(bytes(data))

    def test_first_chunk_not_ihdr(self):
        data = main.PNG_SIGNATURE + make_chunk(b"tEXt", b"hi") + make_chunk(b"IEND", b"")
        with self.assertRaises(ValueError):
            main.validate_png(data)


if __name__ == "__main__":
    unittest.main()
