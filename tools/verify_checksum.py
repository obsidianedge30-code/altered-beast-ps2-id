#!/usr/bin/env python3
"""Validate checksums for repacked ISO/BIN files.

Examples:
  python tools/verify_checksum.py patched.iso \
      --sha256 0123456789abcdef...

  python tools/verify_checksum.py patched.BIN \
      --manifest patched.BIN.manifest.json

  python tools/verify_checksum.py patched.iso \
      --checksum-file SHA256SUMS.txt --algorithm sha256

The file is read only. It is never modified.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


HEX_DIGEST = re.compile(r"^[0-9a-fA-F]+$")
ALGORITHMS = ("md5", "sha1", "sha256", "sha512")


def hash_file(path: Path, algorithm: str) -> str:
    digest = hashlib.new(algorithm)
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def validate_digest(value: str, algorithm: str) -> str:
    normalized = value.strip().lower()
    expected_length = hashlib.new(algorithm).digest_size * 2
    if len(normalized) != expected_length or not HEX_DIGEST.fullmatch(normalized):
        raise ValueError(
            f"checksum {algorithm} harus berupa {expected_length} karakter heksadesimal"
        )
    return normalized


def read_checksum_file(path: Path, target: Path, algorithm: str) -> str:
    """Read a checksum from common `sha256sum` or plain-hash formats."""
    text = path.read_text(encoding="utf-8", errors="replace")
    expected_length = hashlib.new(algorithm).digest_size * 2
    target_names = {target.name, str(target), str(target.resolve())}
    candidates: list[str] = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        token = line.split()[0]
        if len(token) != expected_length or not HEX_DIGEST.fullmatch(token):
            continue
        rest = line[len(token):].strip().lstrip("* ")
        if not rest or rest in target_names or Path(rest).name == target.name:
            candidates.append(token)
    if len(candidates) == 1:
        return candidates[0].lower()
    if len(candidates) > 1:
        raise ValueError(f"lebih dari satu checksum {algorithm} cocok di {path}")
    raise ValueError(f"checksum {algorithm} untuk {target.name} tidak ditemukan di {path}")


def read_manifest_checksum(path: Path, target: Path, algorithm: str) -> str:
    data = json.loads(path.read_text(encoding="utf-8"))
    key = f"{algorithm.lower()}"
    candidates = []
    for candidate_key in (f"output_{key}", key, f"input_{key}"):
        value = data.get(candidate_key)
        if isinstance(value, str):
            candidates.append(value)
    if isinstance(data.get("output"), str):
        manifest_target = Path(data["output"])
        if manifest_target.name != target.name and manifest_target.resolve() != target.resolve():
            raise ValueError(
                f"manifest mengarah ke {manifest_target}, bukan file target {target}"
            )
    if not candidates:
        raise ValueError(f"manifest tidak memiliki checksum {algorithm}")
    return candidates[0]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="file ISO atau BIN hasil repack")
    parser.add_argument("--algorithm", choices=ALGORITHMS, default="sha256")
    parser.add_argument("--expected", help="checksum yang diharapkan")
    parser.add_argument("--sha256", help="shortcut untuk --algorithm sha256 --expected VALUE")
    parser.add_argument("--sha1", help="shortcut untuk --algorithm sha1 --expected VALUE")
    parser.add_argument("--md5", help="shortcut untuk --algorithm md5 --expected VALUE")
    parser.add_argument("--checksum-file", type=Path, help="file checksum seperti SHA256SUMS.txt")
    parser.add_argument("--manifest", type=Path, help="manifest JSON dari ps2_repack.py")
    parser.add_argument("--json", action="store_true", help="cetak hasil sebagai JSON")
    return parser


def choose_expected(args: argparse.Namespace) -> tuple[str, str]:
    shortcuts = [("sha256", args.sha256), ("sha1", args.sha1), ("md5", args.md5)]
    selected = [(algorithm, value) for algorithm, value in shortcuts if value]
    if len(selected) > 1:
        raise ValueError("gunakan hanya satu dari --sha256, --sha1, atau --md5")
    if selected:
        return selected[0]
    sources = [bool(args.expected), bool(args.checksum_file), bool(args.manifest)]
    if sum(sources) > 1:
        raise ValueError("gunakan hanya satu sumber expected checksum")
    if args.expected:
        return args.algorithm, args.expected
    if args.checksum_file:
        return args.algorithm, read_checksum_file(args.checksum_file, args.file, args.algorithm)
    if args.manifest:
        return args.algorithm, read_manifest_checksum(args.manifest, args.file, args.algorithm)
    raise ValueError("tentukan --expected, shortcut hash, --checksum-file, atau --manifest")


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        path = args.file.resolve()
        if not path.is_file():
            raise FileNotFoundError(f"file tidak ditemukan: {path}")
        algorithm, expected_raw = choose_expected(args)
        expected = validate_digest(expected_raw, algorithm)
        actual = hash_file(path, algorithm)
        valid = actual == expected
        result = {
            "file": str(path),
            "size": path.stat().st_size,
            "algorithm": algorithm,
            "expected": expected,
            "actual": actual,
            "valid": valid,
        }
        if args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            status = "PASS" if valid else "FAIL"
            print(f"{status}: {path.name}")
            print(f"{algorithm}: {actual}")
            print(f"expected: {expected}")
        return 0 if valid else 1
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
