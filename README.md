# Altered Beast (PS2): Patch Bahasa Indonesia (beta)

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

## Hak cipta
Altered Beast beserta seluruh asetnya milik SEGA. Repositori ini tidak menyertakan game.
Lisensi MIT hanya berlaku untuk skrip. Terjemahan dibuat dengan bantuan AI.
