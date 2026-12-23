# Altered Beast (PS2): Patch Bahasa Indonesia (beta)

[![Python tests](https://github.com/obsidianedge30-code/altered-beast-ps2-id/actions/workflows/ci.yml/badge.svg)](https://github.com/obsidianedge30-code/altered-beast-ps2-id/actions/workflows/ci.yml)
[![PR #2](https://img.shields.io/badge/PR%20%232-Lihat%20PR-blue?logo=github)](https://github.com/obsidianedge30-code/altered-beast-ps2-id/pull/2)
[![GitHub Actions](https://img.shields.io/badge/GitHub-Actions-2088FF?logo=githubactions&logoColor=white)](https://github.com/obsidianedge30-code/altered-beast-ps2-id/actions)

Terjemahan penggemar untuk **Altered Beast, PS2, versi Europe (SLES-53024)**.
Proyek ini tidak resmi dan tidak terkait dengan SEGA.

> **Beta:** pemasang sudah diuji dengan ISO tiruan, tetapi hasilnya belum diverifikasi menyeluruh di dalam game.

## Cara pakai
1. Siapkan ISO hasil salinan dari disc **milik Anda sendiri**.
2. Taruh `pasang_indonesia.ps1` satu folder dengan ISO itu (hanya satu ISO asli di folder).
3. Sediakan ruang kosong minimal 2 GB, lalu jalankan di Terminal (Windows):
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\pasang_indonesia.ps1
   ```
4. Mainkan `Altered Beast (IDN).iso` dengan bahasa **English**. Boot dari awal, jangan pakai save state.

## Yang sudah diterjemahkan
- Subtitle cerita
- Pesan memory card, jurus, tutorial, petunjuk, ensiklopedia
- Gambar menu utama, menu mode, dan sebagian tulisan dalam permainan

## Belum diterjemahkan
- Suara (tetap bahasa Inggris)
- GAME OVER, sebagian nama monster dan label
- Gambar judul pengaturan TV
- Gambar di file lain yang belum diperiksa

## Untuk kontributor
- Teks ada di folder `terjemahan/`. Teks tidak boleh melebihi ruang byte aslinya.
- Bangun ulang patch: `pip install pillow numpy` lalu `python tools/build.py path/ke/PAT01.AFS`
- Gambar memakai font DejaVu Sans Bold. Jika tidak ada, set variabel lingkungan `FONT` ke file .ttf.
- **Jangan pernah commit ISO, file .BIN/.AFS, atau gambar hasil ekstrak dari game.**
- Pemasang `.ps1` diuji sintaks dan perilaku aman pada Pester/Windows CI dengan ISO sintetis.

## Tool ekstraksi dan repack

Tool lokal di folder `tools/` tidak menyertakan data game. Gunakan hanya pada dump yang Anda miliki sendiri.

Ekstrak AFS standar:

```bash
python tools/ps2_extract.py path/ke/ARCHIVE.AFS work/extracted/archive
```

Ekstrak region BIN dengan offset dan ukuran yang sudah diverifikasi:

```bash
python tools/ps2_extract.py path/ke/PAT01.AFS work/extracted/pat01 \
  --format bin \
  --region LANG_ENG=83003392:44032 \
  --region SUBTITLE_USA=83394560:10752
```

Repack AFS dengan mempertahankan layout asli:

```bash
python tools/ps2_repack.py afs \
  path/ke/ARCHIVE.AFS \
  work/extracted/archive \
  path/ke/ARCHIVE_PATCHED.AFS
```

Patch region BIN dengan ukuran tetap:

```bash
python tools/ps2_repack.py bin \
  path/ke/PAT01.AFS \
  work/extracted/pat01 \
  path/ke/PAT01_PATCHED.AFS \
  --region LANG_ENG=83003392:44032 \
  --region SUBTITLE_USA=83394560:10752
```

Mode AFS `in-place` direkomendasikan karena mempertahankan offset asli. Mode `rebuild` hanya cocok untuk AFS standar yang tidak bergantung pada metadata atau layout khusus game dan membutuhkan konfirmasi eksplisit:

```bash
python tools/ps2_repack.py afs \
  path/ke/ARCHIVE.AFS \
  work/extracted/archive \
  path/ke/ARCHIVE_REBUILT.AFS \
  --mode rebuild \
  --force-rebuild
```

Validasi checksum file hasil repack menggunakan manifest:

```bash
python tools/verify_checksum.py \
  path/ke/PAT01_PATCHED.AFS \
  --manifest path/ke/PAT01_PATCHED.AFS.manifest.json
```

Lihat [`docs/project-structure.md`](docs/project-structure.md) untuk pembagian direktori. File ISO, AFS, BIN, dan hasil ekstraksi diabaikan oleh Git melalui `.gitignore`.

Lihat [`docs/known-issues.md`](docs/known-issues.md) untuk bagian yang belum diterjemahkan,
batasan format AFS/BIN, serta checklist pengujian emulator dan perangkat keras.

Jalankan test sintetis tanpa aset game asli:

```bash
python -m unittest discover -s tests -p 'test_*.py'
```

Pastikan aset game atau dump PS2 tidak ikut dilacak oleh Git:

```bash
python tools/check_repository_assets.py
```

## Hak cipta
Altered Beast beserta seluruh asetnya milik SEGA. Repositori ini tidak menyertakan game.
Lisensi MIT hanya berlaku untuk skrip. Terjemahan dibuat dengan bantuan AI.
