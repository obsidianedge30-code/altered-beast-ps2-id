#!/usr/bin/env python3
"""Extract standard PS2 AFS archives or fixed regions from BIN files.

Examples:
  python tools/ps2_extract.py archive.AFS extracted/afs
  python tools/ps2_extract.py game.BIN extracted/bin \
      --region LANG_ENG=0x04F18000:44032 \
      --region SUBTITLE_USA=0x04F7A000:10752
  python tools/ps2_extract.py archive.AFS extracted/afs --dry-run

The tool only reads a local input file. It does not download, modify, or
repack game data.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


MAX_REASONABLE_FILES = 1_000_000
SAFE_NAME = re.compile(r"[^A-Za-z0-9._-]+")


@dataclass(frozen=True)
class ExtractedFile:
    index: int
    name: str
    offset: int
    size: int
    sha256: str | None = None


def parse_int(value: str) -> int:
    try:
        number = int(value, 0)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"angka tidak valid: {value}") from exc
    if number < 0:
        raise argparse.ArgumentTypeError("angka tidak boleh negatif")
    return number


def safe_name(name: str, fallback: str) -> str:
    cleaned = SAFE_NAME.sub("_", name).strip("._")
    return cleaned or fallback


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validate_range(offset: int, size: int, total_size: int, label: str) -> None:
    if offset < 0 or size < 0:
        raise ValueError(f"{label}: offset/size tidak boleh negatif")
    if offset > total_size or size > total_size - offset:
        raise ValueError(
            f"{label}: range offset={offset} size={size} berada di luar file "
            f"(ukuran {total_size})"
        )


def parse_afs(path: Path) -> list[tuple[str, int, int]]:
    total_size = path.stat().st_size
    with path.open("rb") as stream:
        header = stream.read(8)
        if len(header) != 8 or header[:4] != b"AFS\x00":
            raise ValueError("file bukan AFS standar dengan magic AFS\\x00")
        count = struct.unpack_from("<I", header, 4)[0]
        if count == 0 or count > MAX_REASONABLE_FILES:
            raise ValueError(f"jumlah entry AFS tidak masuk akal: {count}")
        table_end = 8 + count * 8
        if table_end > total_size:
            raise ValueError("tabel entry AFS terpotong")
        stream.seek(8)
        raw_entries = [struct.unpack("<II", stream.read(8)) for _ in range(count)]

    entries: list[tuple[str, int, int]] = []
    ranges: list[tuple[int, int, int]] = []
    for index, (offset, size) in enumerate(raw_entries):
        validate_range(offset, size, total_size, f"AFS entry {index}")
        if size and offset < table_end:
            raise ValueError(f"AFS entry {index} menimpa tabel header")
        if size == 0:
            name = f"file_{index:04d}.bin"
        else:
            name = f"file_{index:04d}.bin"
            ranges.append((offset, offset + size, index))
        entries.append((name, offset, size))

    # Overlapping payloads usually indicate a wrong format or corrupted input.
    for previous, current in zip(sorted(ranges), sorted(ranges)[1:]):
        if current[0] < previous[1]:
            raise ValueError(
                f"payload AFS overlap antara entry {previous[2]} dan {current[2]}"
            )
    return entries


def parse_region(value: str) -> tuple[str, int, int]:
    if "=" not in value or ":" not in value:
        raise argparse.ArgumentTypeError(
            "format region harus NAME=OFFSET:SIZE, contoh LANG=0x1000:4096"
        )
    name, location = value.split("=", 1)
    offset_text, size_text = location.split(":", 1)
    name = safe_name(name, "region")
    try:
        offset = int(offset_text, 0)
        size = int(size_text, 0)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"region tidak valid: {value}") from exc
    if offset < 0 or size <= 0:
        raise argparse.ArgumentTypeError("offset harus >= 0 dan size harus > 0")
    return name, offset, size


def read_items(path: Path, kind: str, regions: Iterable[tuple[str, int, int]]) -> list[tuple[str, int, int]]:
    if kind == "afs":
        return parse_afs(path)
    parsed = list(regions)
    if not parsed:
        raise ValueError("format BIN membutuhkan setidaknya satu --region NAME=OFFSET:SIZE")
    total_size = path.stat().st_size
    for name, offset, size in parsed:
        validate_range(offset, size, total_size, f"BIN region {name}")
    return [(f"{name}.bin", offset, size) for name, offset, size in parsed]


def detect_kind(path: Path) -> str:
    with path.open("rb") as stream:
        return "afs" if stream.read(4) == b"AFS\x00" else "bin"


def extract(path: Path, destination: Path, items: list[tuple[str, int, int]], dry_run: bool, with_hash: bool) -> list[ExtractedFile]:
    if not dry_run:
        destination.mkdir(parents=True, exist_ok=True)
    results: list[ExtractedFile] = []
    used_names: set[str] = set()
    with path.open("rb") as source:
        for index, (name, offset, size) in enumerate(items):
            base = safe_name(name, f"file_{index:04d}.bin")
            candidate = base
            suffix = 1
            while candidate in used_names:
                stem = Path(base).stem
                candidate = f"{stem}_{suffix}{Path(base).suffix}"
                suffix += 1
            used_names.add(candidate)
            source.seek(offset)
            data = source.read(size)
            if len(data) != size:
                raise IOError(f"{path}: data entry {index} terpotong")
            digest = sha256_bytes(data) if with_hash else None
            results.append(ExtractedFile(index, candidate, offset, size, digest))
            if not dry_run:
                (destination / candidate).write_bytes(data)
    return results


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="file AFS atau BIN milik Anda")
    parser.add_argument("output", type=Path, help="folder hasil ekstraksi")
    parser.add_argument("--format", choices=("auto", "afs", "bin"), default="auto")
    parser.add_argument("--region", action="append", type=parse_region, default=[], metavar="NAME=OFFSET:SIZE", help="region BIN; bisa diulang")
    parser.add_argument("--dry-run", action="store_true", help="validasi dan tampilkan rencana tanpa menulis file")
    parser.add_argument("--no-hash", action="store_true", help="jangan hitung SHA-256 untuk manifest")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    path = args.input.resolve()
    destination = args.output.resolve()
    if not path.is_file():
        print(f"error: input tidak ditemukan: {path}", file=sys.stderr)
        return 2
    if destination == path or path.is_relative_to(destination):
        print("error: folder output tidak boleh berada di dalam file input", file=sys.stderr)
        return 2
    try:
        kind = detect_kind(path) if args.format == "auto" else args.format
        items = read_items(path, kind, args.region)
        records = extract(path, destination, items, args.dry_run, not args.no_hash)
        manifest = {
            "input": str(path),
            "input_size": path.stat().st_size,
            "input_sha256": sha256_file(path),
            "format": kind,
            "dry_run": args.dry_run,
            "files": [asdict(record) for record in records],
        }
        print(json.dumps(manifest, indent=2, ensure_ascii=False))
        if not args.dry_run:
            (destination / "manifest.json").write_text(
                json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            print(f"Hasil disimpan di: {destination}", file=sys.stderr)
        return 0
    except (OSError, ValueError, struct.error) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
