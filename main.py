#!/usr/bin/env python3
"""Cutest Cat Picture Showdown — entry program.

Copies the committed cat picture (image.png, 1024x1024 PNG) to the output
location the grader reads: $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
Standard library only; deterministic — the output bytes are exactly the
committed image bytes, every run.
"""
import os
import shutil
import struct
import sys
from pathlib import Path

IMAGE_NAME = "image.png"
OUTPUT_NAME = "entry.png"
MAX_BYTES = 1_048_576  # the gate's 1 MiB cap


def check_png_1024(path: Path) -> None:
    """Fail loudly unless path is a 1024x1024 PNG under the size cap."""
    data = path.read_bytes()
    if len(data) > MAX_BYTES:
        raise SystemExit(f"image over 1 MiB: {len(data)} bytes")
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("image is not a PNG")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        raise SystemExit(f"image is {width}x{height}, must be 1024x1024")


def main() -> int:
    here = Path(__file__).resolve().parent
    src = here / IMAGE_NAME
    if not src.is_file():
        raise SystemExit(f"missing committed image: {src}")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / OUTPUT_NAME
    shutil.copyfile(src, dst)
    check_png_1024(dst)
    print(f"wrote {dst} ({dst.stat().st_size} bytes, 1024x1024 PNG)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
