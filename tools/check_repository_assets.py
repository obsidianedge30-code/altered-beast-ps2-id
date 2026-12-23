#!/usr/bin/env python3
"""Reject tracked game images and PS2 archive assets."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


FORBIDDEN_EXTENSIONS = {
    ".iso",
    ".afs",
    ".bin",
    ".img",
    ".gdi",
    ".cue",
    ".ccd",
    ".mds",
    ".mdf",
    ".xdelta",
    ".ips",
    ".bps",
    ".ppf",
    ".elf",
    ".dump",
}


def tracked_files() -> list[str]:
    result = subprocess.run(
        ["git", "ls-files", "-z"],
        check=True,
        stdout=subprocess.PIPE,
    )
    return [
        value.decode("utf-8", errors="surrogateescape")
        for value in result.stdout.split(b"\0")
        if value
    ]


def forbidden_assets(files: list[str]) -> list[str]:
    return [
        path
        for path in files
        if Path(path.lower()).suffix in FORBIDDEN_EXTENSIONS
    ]


def main() -> int:
    try:
        files = tracked_files()
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"error: cannot inspect tracked files: {exc}", file=sys.stderr)
        return 2

    matches = forbidden_assets(files)
    if matches:
        print("error: tracked game asset(s) detected:", file=sys.stderr)
        for path in matches:
            print(f"  {path}", file=sys.stderr)
        print(
            "Remove these files and keep ISO, AFS, BIN, and dump assets outside Git.",
            file=sys.stderr,
        )
        return 1

    print("PASS: no tracked game assets detected")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
