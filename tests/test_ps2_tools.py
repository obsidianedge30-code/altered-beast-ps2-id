from __future__ import annotations

import json
import importlib.util
import struct
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXTRACT = ROOT / "tools" / "ps2_extract.py"
REPACK = ROOT / "tools" / "ps2_repack.py"
ASSET_CHECK = ROOT / "tools" / "check_repository_assets.py"


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, *args],
        cwd=ROOT,
        check=True,
        text=True,
        capture_output=True,
    )


def make_afs(path: Path) -> None:
    data = bytearray(40)
    data[:4] = b"AFS\x00"
    struct.pack_into("<I", data, 4, 2)
    struct.pack_into("<II", data, 8, 32, 4)
    struct.pack_into("<II", data, 16, 36, 4)
    data[32:36] = b"ABCD"
    data[36:40] = b"WXYZ"
    path.write_bytes(data)


class Ps2ToolsTests(unittest.TestCase):
    def test_repository_asset_check_passes_on_current_tree(self) -> None:
        result = subprocess.run(
            [sys.executable, str(ASSET_CHECK)],
            cwd=ROOT,
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("no tracked game assets detected", result.stdout)

    def test_repository_asset_check_finds_forbidden_extensions(self) -> None:
        spec = importlib.util.spec_from_file_location("check_repository_assets", ASSET_CHECK)
        if spec is None or spec.loader is None:
            self.fail("cannot load asset-check module")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        found = module.forbidden_assets(
            ["README.md", "dump.ISO", "disc.AFS", "memory.BIN", "boot.elf", "raw.dump"]
        )
        self.assertEqual(
            found,
            ["dump.ISO", "disc.AFS", "memory.BIN", "boot.elf", "raw.dump"],
        )

    def test_afs_extract_and_repack(self) -> None:
        with self.subTest(format="afs"):
            from tempfile import TemporaryDirectory

            with TemporaryDirectory() as directory:
                tmp_path = Path(directory)
                original = tmp_path / "original.AFS"
                extracted = tmp_path / "extracted"
                patched = tmp_path / "patched.AFS"
                make_afs(original)

                run(str(EXTRACT), str(original), str(extracted))
                self.assertEqual((extracted / "file_0000.bin").read_bytes(), b"ABCD")
                self.assertEqual((extracted / "file_0001.bin").read_bytes(), b"WXYZ")

                (extracted / "file_0000.bin").write_bytes(b"EFGH")
                run(str(REPACK), "afs", str(original), str(extracted), str(patched))
                self.assertEqual(patched.read_bytes()[32:40], b"EFGH" + b"WXYZ")

                manifest = json.loads(Path(f"{patched}.manifest.json").read_text())
                self.assertEqual(manifest["format"], "afs")
                self.assertEqual(manifest["files"][0]["new_size"], 4)

    def test_bin_fixed_region(self) -> None:
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as directory:
            tmp_path = Path(directory)
            original = tmp_path / "original.BIN"
            source = tmp_path / "regions"
            source.mkdir()
            patched = tmp_path / "patched.BIN"
            original.write_bytes(b"0" * 8 + b"LANGDATA" + b"1" * 4)
            (source / "LANG.bin").write_bytes(b"NEW_DATA")

            run(
                str(REPACK),
                "bin",
                str(original),
                str(source),
                str(patched),
                "--region",
                "LANG=8:8",
            )
            self.assertEqual(patched.read_bytes()[8:16], b"NEW_DATA")

    def test_rebuild_requires_explicit_confirmation(self) -> None:
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as directory:
            tmp_path = Path(directory)
            original = tmp_path / "original.AFS"
            source = tmp_path / "extracted"
            source.mkdir()
            output = tmp_path / "rebuilt.AFS"
            make_afs(original)
            (source / "file_0000.bin").write_bytes(b"EFGH")
            (source / "file_0001.bin").write_bytes(b"IJKL")

            refused = subprocess.run(
                [
                    sys.executable,
                    str(REPACK),
                    "afs",
                    str(original),
                    str(source),
                    str(output),
                    "--mode",
                    "rebuild",
                ],
                cwd=ROOT,
                text=True,
                capture_output=True,
            )
            self.assertEqual(refused.returncode, 1)
            self.assertFalse(output.exists())

            run(
                str(REPACK),
                "afs",
                str(original),
                str(source),
                str(output),
                "--mode",
                "rebuild",
                "--force-rebuild",
            )
            self.assertTrue(output.exists())

    def test_afs_header_overlap_is_rejected(self) -> None:
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as directory:
            tmp_path = Path(directory)
            invalid = tmp_path / "invalid.AFS"
            data = bytearray(40)
            data[:4] = b"AFS\x00"
            struct.pack_into("<I", data, 4, 2)
            struct.pack_into("<II", data, 8, 8, 4)
            struct.pack_into("<II", data, 16, 32, 4)
            invalid.write_bytes(data)
            result = subprocess.run(
                [sys.executable, str(EXTRACT), str(invalid), str(tmp_path / "out")],
                cwd=ROOT,
                text=True,
                capture_output=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("menimpa tabel header", result.stderr)
