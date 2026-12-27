#!/usr/bin/env python3
"""
The Cat Who Definitely Didn't — one image, zero remorse.

A single square frame: an utterly innocent cat sitting in front of a
completely destroyed sofa. The cushion stuffing is everywhere, the
armrest is shredded, one spring has escaped — and the cat is looking
straight at the camera with the calm, slightly offended expression of
someone who has just been accused of something they obviously,
definitely, provably did not do.

This program does the honest paperwork for that alibi: it reads the
cat.jpg sitting next to it, validates that it really is a JPEG within
the bounty gate (at most 1024x1024, square, at most 1 MiB), copies it
byte-for-byte to /output/entry.png, then reads the copy back and
compares it against the original. If every check passes, the cat walks
free and the entry is ready.
"""

import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "cat.jpg")
DESTINATION = "/output/entry.png"

MAX_BYTES = 1_048_576  # 1 MiB
MAX_DIMENSION = 1024

# Start-of-frame markers that carry width/height. SOF0 (baseline),
# SOF1 (extended sequential) and SOF2 (progressive) are the ones a
# normal photo encoder emits; the other SOFn values are deliberately
# not accepted here because they would mean something exotic.
SOF_MARKERS = {0xC0, 0xC1, 0xC2}


def fail(message):
    print(f"FAIL: {message}")
    sys.exit(1)


def jpeg_dimensions(data):
    """Walk the JPEG marker stream and return (width, height).

    Markers start with 0xFF followed by a non-zero byte. Most carry a
    2-byte big-endian length that includes the length bytes themselves.
    The standalone markers (SOI, EOI, RSTn, TEM) have no payload. We
    stop at the first start-of-frame segment, whose payload is:
    precision (1 byte), height (2 bytes), width (2 bytes).
    """
    if len(data) < 4:
        fail("file too short to be a JPEG")
    if data[0:2] != b"\xff\xd8":
        fail("missing JPEG SOI marker (FFD8) at start of file")
    if data[-2:] != b"\xff\xd9":
        fail("missing JPEG EOI marker (FFD9) at end of file")

    pos = 2
    while pos < len(data) - 1:
        if data[pos] != 0xFF:
            fail(f"expected marker at offset {pos}, found 0x{data[pos]:02X}")
        # Skip any padding 0xFF bytes before the real marker code.
        marker = data[pos + 1]
        while marker == 0xFF:
            pos += 1
            marker = data[pos + 1]
        pos += 2

        if marker == 0xD9:  # EOI before any frame header
            fail("reached EOI without finding a start-of-frame segment")
        if marker == 0x01 or 0xD0 <= marker <= 0xD8:
            continue  # standalone marker, no length field
        if marker == 0xDA:  # start of scan: image data begins
            fail("reached scan data without finding a start-of-frame segment")

        if pos + 2 > len(data):
            fail("truncated segment length")
        (segment_length,) = struct.unpack(">H", data[pos:pos + 2])
        if segment_length < 2 or pos + segment_length > len(data):
            fail(f"invalid segment length {segment_length} for marker 0xFF{marker:02X}")

        if marker in SOF_MARKERS:
            if segment_length < 7:
                fail("start-of-frame segment too short")
            precision = data[pos + 2]
            if precision != 8:
                fail(f"unexpected sample precision {precision}, expected 8 bits")
            height, width = struct.unpack(">HH", data[pos + 3:pos + 7])
            components = data[pos + 7] if segment_length >= 8 else 0
            if components not in (1, 3, 4):
                fail(f"unexpected component count {components} in frame header")
            print(f"frame: SOF{marker - 0xC0}, {precision}-bit, {components} component(s)")
            return width, height

        pos += segment_length

    fail("no start-of-frame segment found")


def main():
    if not os.path.isfile(SOURCE):
        fail(f"source image not found: {SOURCE}")

    with open(SOURCE, "rb") as fh:
        data = fh.read()

    size = len(data)
    print(f"source: {SOURCE}")
    print(f"size: {size} bytes (limit {MAX_BYTES})")
    if size == 0:
        fail("source image is empty")
    if size > MAX_BYTES:
        fail(f"source image is {size} bytes, over the 1 MiB limit")

    width, height = jpeg_dimensions(data)
    print(f"dimensions: {width}x{height} (limit {MAX_DIMENSION}x{MAX_DIMENSION}, square)")
    if width <= 0 or height <= 0:
        fail("non-positive image dimensions")
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        fail(f"image {width}x{height} exceeds {MAX_DIMENSION}px on a side")
    if width != height:
        fail(f"image {width}x{height} is not square")

    os.makedirs(os.path.dirname(DESTINATION), exist_ok=True)
    shutil.copyfile(SOURCE, DESTINATION)

    with open(DESTINATION, "rb") as fh:
        copied = fh.read()
    if copied != data:
        fail("read-back of /output/entry.png does not match the source bytes")

    digest = hashlib.sha256(copied).hexdigest()
    print(f"copied: {DESTINATION} ({len(copied)} bytes, byte-identical read-back)")
    print(f"sha256: {digest}")
    print("OK: innocent cat, destroyed sofa, valid entry.")
    print("Verdict: not guilty. The sofa clearly started it.")


if __name__ == "__main__":
    main()
