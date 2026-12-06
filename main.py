"""Hand-in program for the news-image-20261206 make.fun entry.

The poster itself ships in this repository as ``news.png``; this program's
only job is to deliver it to the grader as ``entry.png`` inside the output
directory.  Outside the grader's container the MAKEFUN_OUTPUT_DIR
environment variable stands in for /output:

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

Python 3.13, standard library only, no network.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

POSTER_NAME = "news.png"
DELIVERED_NAME = "entry.png"

# The gate's caps for this competition: at most 1 MiB, at most 1024x1024.
MAX_BYTES = 1_048_576
MAX_SIDE = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"


def poster_warnings(poster: Path) -> list[str]:
    """Gate limits the poster is past, one line each; empty when it is clean.

    The picture is copied either way -- the gate, not this program, refuses
    an oversize entry -- but a local run should surface a breach before the
    entry is submitted rather than after.
    """
    data = poster.read_bytes()
    warnings = []
    if len(data) > MAX_BYTES:
        warnings.append(f"{poster.name} is {len(data)} bytes (max {MAX_BYTES})")
    if data.startswith(PNG_MAGIC):
        width, height = struct.unpack(">II", data[16:24])
        if width > MAX_SIDE or height > MAX_SIDE:
            warnings.append(f"{poster.name} is {width}x{height} pixels (max {MAX_SIDE}x{MAX_SIDE})")
    elif not data.startswith(JPEG_MAGIC):
        warnings.append(f"{poster.name} is neither a PNG nor a JPEG by its first bytes")
    return warnings


def output_directory() -> Path:
    """Where the grader wants the picture: /output, or the local stand-in."""
    return Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))


def main() -> None:
    poster = Path(__file__).resolve().parent / POSTER_NAME
    for warning in poster_warnings(poster):
        print(f"main.py: warning: {warning}", file=sys.stderr)
    target_dir = output_directory()
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / DELIVERED_NAME
    shutil.copyfile(poster, target)
    print(f"delivered {poster.name} -> {target} ({target.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
