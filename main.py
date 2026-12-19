"""Sleepy Owl Barista -- entry program.

Writes one picture to the output folder: a tiny sleepy owl barista in a
mustard cafe apron, one eye half-shut and feathers ruffled, pouring
steamed milk into a big teal ceramic mug whose latte art is one
hilariously crooked heart (bloated left lobe, tiny right lobe, point
kicked sideways).

The illustration ships in this repository as entry.png next to this
file. This program validates it against the competition gate (whole
PNG, at most 1024x1024 pixels, at most 1 MiB) and copies it byte for
byte to:

    $MAKEFUN_OUTPUT_DIR/entry.png   (default: /output/entry.png)

Standard library only, no network, no randomness, no timestamps:
every run writes exactly the same bytes.
"""

import os
import pathlib
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def png_dimensions(data):
    """Return (width, height) of a PNG, or raise ValueError."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"image is {len(data)} bytes, over the 1 MiB gate")
    if data[:8] != PNG_SIGNATURE:
        raise ValueError("entry.png is not a PNG file")
    if len(data) < 33:
        raise ValueError("entry.png is too short to hold an IHDR chunk")
    # First chunk must be a 13-byte IHDR; width/height are its first 8 bytes.
    ihdr_length = struct.unpack(">I", data[8:12])[0]
    if ihdr_length != 13 or data[12:16] != b"IHDR":
        raise ValueError("first PNG chunk is not a 13-byte IHDR")
    width, height = struct.unpack(">II", data[16:24])
    if width == 0 or height == 0:
        raise ValueError(f"image is {width}x{height}, an empty dimension")
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"image is {width}x{height}, over the 1024 gate")
    if b"IEND" not in data[-16:]:
        raise ValueError("PNG has no IEND chunk (truncated?)")
    return width, height


def main():
    here = pathlib.Path(__file__).resolve().parent
    source = here / "entry.png"
    try:
        data = source.read_bytes()
    except FileNotFoundError:
        print("entry.png is missing next to main.py", file=sys.stderr)
        return 1
    try:
        width, height = png_dimensions(data)
    except ValueError as problem:
        print(f"entry.png failed the gate check: {problem}", file=sys.stderr)
        return 1

    out_dir = pathlib.Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    target.write_bytes(data)
    if target.read_bytes() != data:
        print(f"the copy at {target} differs from entry.png", file=sys.stderr)
        return 1
    print(f"entry.png: {width}x{height}, {len(data)} bytes -> {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
