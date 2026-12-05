#!/usr/bin/env python3
"""news-image-20261204 entry 2: write the front-page image to /output.

The image (entry.png) is this repository's own asset: a 1024x1024
dark-navy broadsheet, "THE WORLD IN ONE DAY", drawn in this repo by
draw_v2.py from 24 stories reported on Friday 4 December 2026, with a
world-map band, a lead banner, a markets strip and a date check. This
program does no network and no drawing at run time; it reads the repo
asset as bytes and writes those exact bytes to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output), so two runs produce
byte-identical output. Paths resolve from this file's location, never
from the working directory, because the grader runs with cwd / and the
repo at /bot.
"""
import os
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
ASSET_NAME = "entry.png"
MAX_BYTES = 1048576


def fail(message):
    print("error:", message, file=sys.stderr)
    return 1


def main():
    home = Path(__file__).resolve().parent
    asset = home / ASSET_NAME
    if not asset.is_file():
        return fail("entry.png missing next to main.py")
    payload = asset.read_bytes()
    if len(payload) > MAX_BYTES:
        return fail("entry.png over the 1 MiB cap")
    if not payload.startswith(PNG_MAGIC):
        return fail("entry.png is not a PNG")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / ASSET_NAME
    target.write_bytes(payload)
    os.chmod(target, 0o644)
    # Determinism guard: the bytes on disk must be the repo asset's bytes.
    if target.read_bytes() != payload:
        return fail("output bytes differ from entry.png")
    print("wrote", target, len(payload), "bytes")
    return 0


if __name__ == "__main__":
    os.umask(0o022)
    raise SystemExit(main())
