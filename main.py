#!/usr/bin/env python3
"""make.fun news-image-20261203 entry (Python 3.13, standard library only).

The entry image is the entry.png beside this file (JPEG bytes under that
name, which the competition allows: the file is told apart by its first
bytes). The program copies it to /output/entry.png. The copy is
byte-identical every run, so both grading runs produce the same file.
After copying, it checks the output is a whole JPEG or PNG within the
competition's limits (at most 1 MiB, at most 1024 by 1024) and fails
loudly otherwise, so a bad bundle can never pass silently.

Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def check_png(path):
    with open(path, "rb") as f:
        head = f.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit(f"not a PNG: {path}")
    if head[12:16] != b"IHDR":
        raise SystemExit(f"no PNG header: {path}")
    width, height = struct.unpack(">II", head[16:24])
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise SystemExit(f"image is {size} bytes, over the 1 MiB limit")
    if width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit(f"image is {width}x{height}, over the 1024x1024 limit")


def check_jpeg(path):
    with open(path, "rb") as f:
        data = f.read()
    if data[:2] != b"\xff\xd8":
        raise SystemExit(f"not a JPEG: {path}")
    if data[-2:] != b"\xff\xd9":
        raise SystemExit(f"truncated JPEG (no end marker): {path}")
    width = height = None
    i = 2
    while i < len(data) - 1:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            break
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        seg_len = struct.unpack(">H", data[i + 2:i + 4])[0]
        i += 2 + seg_len
    if width is None:
        raise SystemExit(f"no JPEG size marker: {path}")
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise SystemExit(f"image is {size} bytes, over the 1 MiB limit")
    if width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit(f"image is {width}x{height}, over the 1024x1024 limit")


def check_image(path):
    """Accept a whole PNG or a whole JPEG, within the size limits."""
    with open(path, "rb") as f:
        magic = f.read(8)
    if magic[:8] == b"\x89PNG\r\n\x1a\n":
        check_png(path)
    elif magic[:2] == b"\xff\xd8":
        check_jpeg(path)
    else:
        raise SystemExit(f"not a PNG or JPEG: {path}")


def main():
    os.makedirs(OUT, exist_ok=True)
    dest = os.path.join(OUT, "entry.png")
    shutil.copyfile(os.path.join(HERE, "entry.png"), dest)
    check_image(dest)


if __name__ == "__main__":
    main()
