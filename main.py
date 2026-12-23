#!/usr/bin/env python3
"""Entry program for the make.fun cat-mug bounty.

Copies the bundled entry.png beside this file to /output/entry.png.
Standard library only, no network, deterministic: the same bytes go
out on every run. Falls back to ./output when /output is not
writable (local testing outside the sandbox).
"""

import os
import shutil
import sys


def output_dir() -> str:
    try:
        os.makedirs("/output", exist_ok=True)
        probe = os.path.join("/output", ".write-probe")
        with open(probe, "wb") as handle:
            handle.write(b"")
        os.remove(probe)
        return "/output"
    except OSError:
        fallback = os.path.join(os.getcwd(), "output")
        os.makedirs(fallback, exist_ok=True)
        return fallback


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        print(f"entry.png not found beside main.py: {source}", file=sys.stderr)
        return 1
    destination = os.path.join(output_dir(), "entry.png")
    shutil.copyfile(source, destination)
    print(f"wrote {destination} ({os.path.getsize(destination)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
