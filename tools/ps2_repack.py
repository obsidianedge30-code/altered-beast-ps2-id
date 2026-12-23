#!/usr/bin/env python3
"""Repack modified PS2 AFS/BIN data without changing the input file.

AFS examples:
  # Safest: preserve the original archive layout.
  python tools/ps2_repack.py afs original.AFS work/extracted/archive patched.AFS

  # Rebuild a standard AFS with aligned payloads.
  python tools/ps2_repack.py afs original.AFS work/extracted/archive patched.AFS \
      --mode rebuild --force-rebuild --alignment 0x800

BIN examples:
  python tools/ps2_repack.py bin original.BIN work/extracted/pat01 patched.BIN \
      --region LANG_ENG=83003392:44032 \
      --region SUBTITLE_USA=83394560:10752

The tool never edits the input file. BIN regions must keep their original
size because changing one region would invalidate all following offsets.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import struct
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, Callable


MAX_REASONABLE_FILES = 1_000_000


@dataclass(frozen=True)
class AfsEntry:
    index: int
    offset: int
    size: int


@dataclass(frozen=True)
class Region:
    name: str
    offset: int
    size: int


def parse_int(value: str) -> int:
    try:
        number = int(value, 0)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"angka tidak valid: {value}") from exc
    if number < 0:
        raise argparse.ArgumentTypeError("angka tidak boleh negatif")
    return number


def parse_region(value: str) -> Region:
    if "=" not in value or ":" not in value:
        raise argparse.ArgumentTypeError(
            "format region harus NAME=OFFSET:SIZE, contoh LANG=0x1000:4096"
        )
    name, location = value.split("=", 1)
    offset_text, size_text = location.split(":", 1)
    try:
        offset = int(offset_text, 0)
        size = int(size_text, 0)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"region tidak valid: {value}") from exc
    if not name or offset < 0 or size <= 0:
        raise argparse.ArgumentTypeError("nama tidak kosong, offset >= 0, size > 0")
    return Region(name, offset, size)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def validate_range(offset: int, size: int, total: int, label: str) -> None:
    if offset < 0 or size < 0 or offset > total or size > total - offset:
        raise ValueError(
            f"{label}: offset={offset}, size={size} berada di luar file ukuran {total}"
        )


def read_afs_entries(path: Path) -> tuple[bytes, list[AfsEntry]]:
    total = path.stat().st_size
    with path.open("rb") as stream:
        header = stream.read(8)
        if len(header) != 8 or header[:4] != b"AFS\x00":
            raise ValueError("file bukan AFS standar dengan magic AFS\\x00")
        count = struct.unpack_from("<I", header, 4)[0]
        if count == 0 or count > MAX_REASONABLE_FILES:
            raise ValueError(f"jumlah entry AFS tidak masuk akal: {count}")
        table_size = 8 + count * 8
        if table_size > total:
            raise ValueError("tabel entry AFS terpotong")
        stream.seek(0)
        table = stream.read(table_size)
        entries: list[AfsEntry] = []
        for index in range(count):
            offset, size = struct.unpack_from("<II", table, 8 + index * 8)
            validate_range(offset, size, total, f"AFS entry {index}")
            if size and offset < table_size:
                raise ValueError(f"AFS entry {index} menimpa tabel header")
            entries.append(AfsEntry(index, offset, size))
    return table, entries


def source_file(source_dir: Path, index: int) -> Path:
    path = source_dir / f"file_{index:04d}.bin"
    if not path.is_file():
        raise FileNotFoundError(f"file hasil ekstraksi tidak ditemukan: {path}")
    return path


def check_afs_overlaps(entries: list[AfsEntry]) -> None:
    payloads = sorted((e.offset, e.offset + e.size, e.index) for e in entries if e.size)
    for previous, current in zip(payloads, payloads[1:]):
        if current[0] < previous[1]:
            raise ValueError(
                f"payload AFS overlap antara entry {previous[2]} dan {current[2]}"
            )


def atomic_patch(path: Path, destination: Path, patcher: Callable[[BinaryIO], None]) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(prefix=f".{destination.name}.", dir=destination.parent, delete=False) as temp:
        temp_path = Path(temp.name)
    try:
        shutil.copyfile(path, temp_path)
        with temp_path.open("r+b") as stream:
            patcher(stream)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_path, destination)
    finally:
        temp_path.unlink(missing_ok=True)


def patch_afs_in_place(original: Path, source_dir: Path, output: Path) -> list[dict]:
    _, entries = read_afs_entries(original)
    check_afs_overlaps(entries)
    source_data: list[tuple[AfsEntry, bytes]] = []
    for entry in entries:
        source = source_file(source_dir, entry.index)
        data = source.read_bytes()
        if len(data) > entry.size:
            raise ValueError(
                f"entry {entry.index} terlalu besar: {len(data)} > {entry.size}; "
                "gunakan mode rebuild atau pendekkan data"
            )
        source_data.append((entry, data))
    records: list[dict] = []
    def apply(destination: BinaryIO) -> None:
        for entry, data in source_data:
            destination.seek(entry.offset)
            destination.write(data)
            if len(data) < entry.size:
                destination.write(b"\x00" * (entry.size - len(data)))
            destination.seek(8 + entry.index * 8 + 4)
            destination.write(struct.pack("<I", len(data)))
            records.append({
                "index": entry.index,
                "offset": entry.offset,
                "original_size": entry.size,
                "new_size": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            })
    atomic_patch(original, output, apply)
    return records


def align(value: int, alignment: int) -> int:
    return (value + alignment - 1) // alignment * alignment


def patch_afs_rebuild(original: Path, source_dir: Path, output: Path, alignment: int) -> list[dict]:
    _, entries = read_afs_entries(original)
    check_afs_overlaps(entries)
    if alignment <= 0 or alignment & (alignment - 1):
        raise ValueError("alignment harus berupa pangkat dua positif, misalnya 0x800")

    data_start = align(8 + len(entries) * 8, alignment)
    rebuilt = bytearray(data_start)
    rebuilt[:4] = b"AFS\x00"
    struct.pack_into("<I", rebuilt, 4, len(entries))
    records: list[dict] = []
    cursor = data_start
    for entry in entries:
        source = source_file(source_dir, entry.index)
        data = source.read_bytes()
        cursor = align(cursor, alignment)
        if len(rebuilt) < cursor:
            rebuilt.extend(b"\x00" * (cursor - len(rebuilt)))
        offset = cursor
        rebuilt.extend(data)
        cursor += len(data)
        struct.pack_into("<II", rebuilt, 8 + entry.index * 8, offset, len(data))
        records.append({
            "index": entry.index,
            "offset": offset,
            "original_offset": entry.offset,
            "original_size": entry.size,
            "new_size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        })
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(prefix=f".{output.name}.", dir=output.parent, delete=False) as temp:
        temp_path = Path(temp.name)
        temp.write(rebuilt)
        temp.flush()
        os.fsync(temp.fileno())
    try:
        os.replace(temp_path, output)
    finally:
        temp_path.unlink(missing_ok=True)
    return records


def load_regions(values: list[Region], manifest: Path | None) -> list[Region]:
    if values:
        return values
    if not manifest:
        raise ValueError("BIN membutuhkan --region atau --manifest")
    data = json.loads(manifest.read_text(encoding="utf-8"))
    regions: list[Region] = []
    for item in data.get("files", []):
        name = Path(item["name"]).stem
        regions.append(Region(name, int(item["offset"]), int(item["size"])))
    if not regions:
        raise ValueError("manifest tidak memiliki daftar files")
    return regions


def patch_bin(original: Path, source_dir: Path, output: Path, regions: list[Region]) -> list[dict]:
    total = original.stat().st_size
    for region in regions:
        validate_range(region.offset, region.size, total, f"BIN region {region.name}")
    source_data: list[tuple[Region, bytes]] = []
    for region in regions:
        source = source_dir / f"{region.name}.bin"
        if not source.is_file():
            raise FileNotFoundError(f"file region tidak ditemukan: {source}")
        data = source.read_bytes()
        if len(data) != region.size:
            raise ValueError(
                f"region {region.name} berubah ukuran: {len(data)} != {region.size}; "
                "BIN hanya dapat dipatch dengan ukuran yang sama"
            )
        source_data.append((region, data))
    records: list[dict] = []
    def apply(destination: BinaryIO) -> None:
        for region, data in source_data:
            destination.seek(region.offset)
            destination.write(data)
            records.append({
                "name": region.name,
                "offset": region.offset,
                "size": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            })
    atomic_patch(original, output, apply)
    return records


def write_report(output: Path, payload: dict) -> None:
    report = output.with_suffix(output.suffix + ".manifest.json")
    report.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    afs = sub.add_parser("afs", help="repack file AFS")
    afs.add_argument("original", type=Path)
    afs.add_argument("source_dir", type=Path, help="folder file_0000.bin, file_0001.bin, ...")
    afs.add_argument("output", type=Path)
    afs.add_argument("--mode", choices=("in-place", "rebuild"), default="in-place")
    afs.add_argument(
        "--force-rebuild",
        action="store_true",
        help="konfirmasi eksplisit bahwa metadata/layout AFS standar sudah diverifikasi",
    )
    afs.add_argument("--alignment", type=parse_int, default=0x800)

    bin_parser = sub.add_parser("bin", help="patch region file BIN")
    bin_parser.add_argument("original", type=Path)
    bin_parser.add_argument("source_dir", type=Path)
    bin_parser.add_argument("output", type=Path)
    bin_parser.add_argument("--region", action="append", type=parse_region, default=[])
    bin_parser.add_argument("--manifest", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if not args.original.is_file():
            raise FileNotFoundError(f"input tidak ditemukan: {args.original}")
        if not args.source_dir.is_dir():
            raise FileNotFoundError(f"folder sumber tidak ditemukan: {args.source_dir}")
        if args.original.resolve() == args.output.resolve():
            raise ValueError("output harus berbeda dari file input")
        if args.command == "afs":
            if args.mode == "in-place":
                records = patch_afs_in_place(args.original, args.source_dir, args.output)
            else:
                if not args.force_rebuild:
                    raise ValueError(
                        "mode rebuild dapat menghapus metadata AFS; ulangi dengan --force-rebuild "
                        "setelah format archive diverifikasi"
                    )
                records = patch_afs_rebuild(args.original, args.source_dir, args.output, args.alignment)
            kind = "afs"
        else:
            regions = load_regions(args.region, args.manifest)
            records = patch_bin(args.original, args.source_dir, args.output, regions)
            kind = "bin"
        payload = {
            "format": kind,
            "mode": getattr(args, "mode", "fixed-region"),
            "original": str(args.original.resolve()),
            "original_sha256": sha256(args.original),
            "output": str(args.output.resolve()),
            "output_sha256": sha256(args.output),
            "files": records,
        }
        write_report(args.output, payload)
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0
    except (OSError, ValueError, json.JSONDecodeError, struct.error) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
