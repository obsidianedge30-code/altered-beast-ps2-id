# Known Issues dan Batasan Validasi

Dokumen ini mencatat batasan yang sudah diketahui. Status beta berarti patch belum
divalidasi pada semua perangkat atau semua salinan PS2.

## Status patch

- Patch hanya ditargetkan untuk **Altered Beast PS2 Europe (SLES-53024)**.
- Pemasang hanya mendukung satu ISO asli di folder skrip.
- Patch menghasilkan `Altered Beast (IDN).iso` dan tidak mengubah ISO sumber.
- Verifikasi saat ini didasarkan pada fixture sintetis, bukan aset game asli.
- Masih memerlukan pengujian menyeluruh pada emulator dan perangkat PS2.

## Bagian yang belum diterjemahkan

- Suara dan audio tetap bahasa Inggris.
- Teks `GAME OVER`.
- Sebagian nama monster dan label.
- Gambar judul pengaturan TV.
- Gambar dan file lain yang belum diperiksa.

## Batasan teknik

### AFS in-place

Mode `in-place` tidak boleh membuat entry hasil patch lebih besar dari entry asli.
Panjang yang lebih pendek dipenuhi dengan byte nol sampai ukuran entry lama.
Gunakan mode ini sebagai jalur default untuk layout AFS khusus game.

### AFS rebuild

Mode `rebuild` dapat mengubah offset, layout, dan metadata. Mode ini hanya boleh
digunakan setelah format AFS dan alignment file diverifikasi. Skrip mewajibkan
`--force-rebuild` untuk mencegah penggunaan tanpa konfirmasi.

### Region BIN

Patch region BIN hanya mendukung ukuran tetap. Ukuran setiap file region yang
diganti harus sama dengan ukuran region aslinya. Perubahan panjang dapat
menggeser offset berikutnya dan merusak isi file.

### Pemasang PowerShell

Pemasang mencari empat region dengan tanda dan SHA-256 yang sudah diketahui. Pemasang
menolak operasi bila salah satu region tidak cocok. Pemasang belum memverifikasi serial
disc atau SHA-256 seluruh ISO, sehingga hasil tetap memerlukan verifikasi manual untuk
memastikan versi dan layout yang tepat. Perubahan skrip `.ps1` memerlukan pemeriksaan
manual pada PowerShell/Windows untuk hasil ISO nyata. Sintaks dan perilaku mismatch
dasar diuji otomatis oleh Pester pada Windows CI.

## Checklist validasi emulator

1. Verifikasi SHA-256 dan versi serial `SLES-53024`.
2. Buat cadangan ISO sumber.
3. Jalankan pemasang pada ISO milik sendiri.
4. Bandingkan ukuran ISO sumber dengan hasil patch.
5. Jalankan hasil patch pada emulator dengan save state dinonaktifkan.
6. Mulai dari game baru dan buka setiap scene, menu, memory card, tutorial, dan ensiklopedia.
7. Catat teks terpotong, font rusak, crash, atau perubahan data yang tidak sengaja.
8. Simpan log versi emulator, firmware, renderer, dan build patch.
9. Jalankan `verify_checksum.py` pada output bila manifest tersedia.

## Checklist validasi perangkat keras

1. Gunakan media atau metode pemuatan yang sesuai dengan perangkat dan lisensi Anda.
2. Uji pada perangkat PS2 menggunakan ISO dari dump milik sendiri.
3. Tes memori card yang bersih dan kartu yang sudah memiliki save.
4. Tes resolusi/progressive options yang didukung, jika tersedia.
5. Putar dari tahap awal sampai kredit dan seluruh mode yang dapat dijangkau.
6. Konfirmasi tidak ada freeze, corrupted save, atau audio yang hilang.
7. Laporkan model PS2, region console, dan jenis media pemuatan.

## Pelaporan issue

Saat melaporkan masalah, lampirkan:

- SHA-256 ISO sumber;
- serial dan region game;
- versi emulator atau model PS2;
- langkah reproduksi;
- screenshot atau video;
- versi skrip/commit patch.

Jangan lampirkan ISO, disc image, dump AFS/BIN/ELF, patch disk, atau aset hasil
ekstraksi ke issue atau pull request. Daftar format larangan yang lengkap ada pada
`.gitignore` dan `tools/check_repository_assets.py`.
