"""Houseplant review entry: copy entry.txt to the make.fun output dir.

Stdlib only, no network. Refuses anything over 1 MiB or anything that is
not plain UTF-8 text, then verifies the copy byte for byte.
"""

import os
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
SOURCE_NAME = "entry.txt"
DEST_NAME = "entry.txt"


def die(message: str) -> "SystemExit":
    print(f"error: {message}", file=sys.stderr)
    return SystemExit(1)


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / SOURCE_NAME
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("error: MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    dest = Path(out_dir) / DEST_NAME
    if not source.is_file():
        print(f"error: {source} not found", file=sys.stderr)
        return 1
    data = source.read_bytes()
    if len(data) > MAX_BYTES:
        print(
            f"error: {SOURCE_NAME} is {len(data)} bytes, over the 1 MiB limit",
            file=sys.stderr,
        )
        return 1
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        print(f"error: {SOURCE_NAME} is not valid UTF-8 text", file=sys.stderr)
        return 1
    if not text.strip():
        print(f"error: {SOURCE_NAME} is empty or only whitespace", file=sys.stderr)
        return 1

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    copied = dest.read_bytes()
    if copied != data:
        print(
            "error: copied file differs from the source; refusing to continue",
            file=sys.stderr,
        )
        return 1
    print(f"wrote {dest} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
