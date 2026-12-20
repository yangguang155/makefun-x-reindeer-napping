#!/usr/bin/env python3
"""Entry for make.fun bounty: Santa's Reindeer Caught Napping on the Job.

The judged picture ships in this repository as entry.png (1024x1024).
This program validates the asset and copies it byte-for-byte to
/output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png), so the offline
sandbox run reproduces exactly the judged image. Standard library
only, no network. The repository may be mounted read-only, so the
only write target is the output directory, with a fallback to the
current directory when /output cannot be created.
"""

import os
import shutil
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1_048_576  # 1 MiB gate


def check_png(path):
    """Fail loudly unless the shipped asset is a 1024x1024 PNG
    within the 1 MiB gate, so a bad asset never reaches /output."""
    with open(path, "rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        raise SystemExit(f"{path} is not a PNG")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise SystemExit(
            f"{path} is {width}x{height}, gate wants 1024x1024"
        )


def output_dir():
    """Pick the output directory, falling back to the cwd."""
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out, exist_ok=True)
    except OSError:
        out = os.getcwd()
    return out


def main():
    # Validate first, then copy: a bad asset must fail before any write.
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    check_png(src)
    dst = os.path.join(output_dir(), "entry.png")
    if os.path.abspath(src) != os.path.abspath(dst):
        shutil.copyfile(src, dst)
    size = os.path.getsize(dst)
    if size > MAX_BYTES:
        print(
            f"entry.png is {size} bytes, over the 1 MiB gate",
            file=sys.stderr,
        )
        return 1
    print(f"wrote {dst} ({size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
