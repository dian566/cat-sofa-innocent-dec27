#!/usr/bin/env python3
"""The Cat Who Definitely Didn't Touch the Sofa — a make.fun entry.

One image, no caption: an orange tabby sits bolt upright beside a
wrecked grey sofa, wide-eyed and angelic, a tuft of stuffing stuck
on its head, while claw tears, bursting stuffing, scattered fur
and a toppled cushion tell the real story.
"""

import os
import shutil
import struct

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cat.jpg")
OUTPUT_PATH = "/output/entry.png"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Read width and height from a JPEG's start-of-frame marker."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("source image is not a JPEG")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG marker stream")
        marker = data[pos + 1]
        length = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        pos += 2 + length
    raise ValueError("no start-of-frame marker in JPEG")


def validate(data: bytes) -> tuple[int, int]:
    """Fail loudly if the image would break the gate.

    Gate: /output/entry.png is a whole PNG or JPEG, at most
    1 MiB and 1024 by 1024 pixels.
    """
    if not data:
        raise ValueError("image is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(f"image is {len(data)} bytes, cap is {MAX_BYTES}")
    width, height = jpeg_size(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"image is {width}x{height}, cap is {MAX_SIDE} a side")
    if width != height:
        # The staging is square on purpose: cat left, wreckage right,
        # so the joke survives a thumbnail crop from any side.
        raise ValueError(f"image is {width}x{height}, expected square")
    if data[-2:] != b"\xff\xd9":
        raise ValueError("JPEG does not end with its end-of-image marker")
    return width, height


def main() -> None:
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    width, height = validate(data)
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT_PATH)
    with open(OUTPUT_PATH, "rb") as fh:
        written = fh.read()
    if written != data:
        raise ValueError("written image does not match the validated source")
    validate(written)
    # The cat, for the record, has never seen this sofa before.
    print(f"wrote {len(written)} bytes, {width}x{height}, to {OUTPUT_PATH}")
    print("one innocent cat, one wrecked sofa, no caption needed")


if __name__ == "__main__":
    main()
