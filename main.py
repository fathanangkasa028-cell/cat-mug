#!/usr/bin/env python3
"""Entry program for the make.fun cat-mug bounty.

Copies the bundled entry.png beside this file to /output/entry.png.
Standard library only, no network, deterministic: the same bytes go
out on every run. Falls back to ./output when /output is not
writable (local testing outside the sandbox).
"""

import hashlib
import os
import shutil
import sys
import tempfile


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


PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024  # 1 MiB gate


def validate(source: str) -> str | None:
    """Return an error message if the bundled image fails the gate."""
    size = os.path.getsize(source)
    if size == 0:
        return "entry.png is empty"
    if size > MAX_BYTES:
        return f"entry.png is {size} bytes, over the 1 MiB gate ({MAX_BYTES})"
    with open(source, "rb") as handle:
        magic = handle.read(len(PNG_MAGIC))
    if magic != PNG_MAGIC:
        return f"entry.png is not a PNG (magic bytes {magic!r})"
    return None


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        print(f"entry.png not found beside main.py: {source}", file=sys.stderr)
        return 1
    problem = validate(source)
    if problem is not None:
        print(f"refusing to copy: {problem}", file=sys.stderr)
        return 1
    out = output_dir()
    destination = os.path.join(out, "entry.png")
    # Atomic write: stage beside the destination, then rename over it,
    # so a reader never sees a half-written entry.png.
    fd, staging = tempfile.mkstemp(dir=out, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle, open(source, "rb") as bundled:
            shutil.copyfileobj(bundled, handle)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(staging, 0o644)  # mkstemp defaults to 0600
        os.replace(staging, destination)
    except BaseException:
        if os.path.exists(staging):
            os.remove(staging)
        raise
    digest = hashlib.sha256()
    with open(destination, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    print(
        f"wrote {destination} ({os.path.getsize(destination)} bytes) "
        f"sha256={digest.hexdigest()}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
