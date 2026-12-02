#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown -- entry program.

Writes the AI-generated kitten picture bundled in this repository
(kitten.jpg, 1024x1024 JPEG) to /output/entry.png, the path the
make.fun gate reads. The gate accepts a whole PNG or JPEG of at most
1 MiB and 1024x1024 pixels; this picture is 191,927 bytes at
1024x1024, so it passes.

Deterministic: the output bytes are exactly the committed picture
bytes. No clock, no randomness, no network, no input other than the
bundled file. Run it with `python3 main.py`.
"""

import hashlib
import os
import sys

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kitten.jpg")
MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024


def jpeg_dimensions(data):
    """Return (width, height) of a JPEG, or None if it is not one."""
    if data[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            return None
        marker = data[i + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        size = (data[i + 2] << 8) | data[i + 3]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height = (data[i + 5] << 8) | data[i + 6]
            width = (data[i + 7] << 8) | data[i + 8]
            return width, height
        i += 2 + size
    return None


def main():
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)

    with open(SOURCE, "rb") as f:
        data = f.read()

    if data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        print("kitten.jpg is not a whole JPEG", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print("kitten.jpg is %d bytes, over the 1 MiB gate" % len(data),
              file=sys.stderr)
        return 1
    dims = jpeg_dimensions(data)
    if dims is None:
        print("kitten.jpg has no JPEG frame to read", file=sys.stderr)
        return 1
    if dims[0] > MAX_DIMENSION or dims[1] > MAX_DIMENSION:
        print("kitten.jpg is %dx%d, over the 1024x1024 gate" % dims,
              file=sys.stderr)
        return 1

    dest = os.path.join(out_dir, "entry.png")
    with open(dest, "wb") as f:
        f.write(data)
    # Self-check: what landed on disk must be exactly what was read.
    with open(dest, "rb") as f:
        written = f.read()
    if written != data:
        print("entry.png on disk differs from kitten.jpg", file=sys.stderr)
        return 1
    print("wrote %s: %d bytes, %dx%d, sha256=%s"
          % (dest, len(data), dims[0], dims[1],
             hashlib.sha256(data).hexdigest()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
