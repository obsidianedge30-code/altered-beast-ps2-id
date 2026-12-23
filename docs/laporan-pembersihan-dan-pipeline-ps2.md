# Laporan pembersihan Git dan pipeline modifikasi game PS2

Project yang ditinjau adalah patch bahasa Indonesia untuk game PS2. Struktur saat ini sudah memisahkan script Python, data terjemahan, dan installer PowerShell. Perbaikan paling penting adalah membersihkan file besar dari seluruh history Git, memisahkan file sumber dari hasil ekstraksi, lalu menambahkan pipeline ekstraksi yang dapat menghasilkan manifest hash.

## 1. Membersihkan file besar yang sudah terlanjur di-commit

`.gitignore` hanya mencegah file baru masuk ke commit. File besar yang sudah pernah masuk ke commit tetap berada di history Git sampai history tersebut ditulis ulang.

### 1.1 Periksa file besar di seluruh history

Jalankan perintah berikut dari root repository:

```bash
git rev-list --objects --all \
  | git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' \
  | sed -n 's/^blob //p' \
  | sort -k2nr \
  | head -30
```

Untuk mencari file ISO, AFS, BIN, atau image disk:

```bash
git log --all --full-history -- '*.iso' '*.ISO' '*.afs' '*.AFS' '*.bin' '*.BIN'
```

Simpan salinan repository atau buat mirror backup sebelum menulis ulang history.

### 1.2 Jika file hanya ada di commit terakhir dan belum dipush

Jika commit belum dikirim ke remote, cara paling sederhana adalah membuat ulang commit:

```bash
git status
git rm --cached path/ke/file-besar.iso
echo '*.iso' >> .gitignore
git add .gitignore
git commit --amend --no-edit
```

Jika file ada di beberapa commit lokal, gunakan interactive rebase:

```bash
git rebase -i --rebase-merges --root
```

Ubah commit yang memuat file besar menjadi `edit`, lalu pada setiap titik tersebut jalankan:

```bash
git rm --cached --ignore-unmatch path/ke/file-besar.iso
git commit --amend --no-edit
git rebase --continue
```

Untuk repository yang sudah dipush atau file muncul di banyak commit, gunakan `git-filter-repo`.

### 1.3 Hapus path dari seluruh history dengan git-filter-repo

Install sekali di lingkungan kerja:

```bash
python -m pip install git-filter-repo
```

Buat mirror clone baru agar repository kerja asli tetap menjadi cadangan:

```bash
git clone --mirror https://github.com/USERNAME/REPOSITORY.git repository-clean.git
cd repository-clean.git
```

Hapus path tertentu dari seluruh history:

```bash
git filter-repo --path path/ke/file-besar.iso --invert-paths
```

Hapus semua file dengan ekstensi game yang tidak boleh berada di Git:

```bash
git filter-repo \
  --path-glob '*.iso' \
  --path-glob '*.ISO' \
  --path-glob '*.afs' \
  --path-glob '*.AFS' \
  --path-glob '*.bin' \
  --path-glob '*.BIN' \
  --path-glob '*.img' \
  --path-glob '*.gdi' \
  --path-glob '*.cue' \
  --path-glob '*.ccd' \
  --path-glob '*.mds' \
  --path-glob '*.mdf' \
  --path-glob '*.dump' \
  --path-glob '*.elf' \
  --path-glob '*.xdelta' \
  --path-glob '*.ips' \
  --path-glob '*.bps' \
  --path-glob '*.ppf' \
  --invert-paths
```

Tambahkan aturan `.gitignore` pada working tree biasa, commit, lalu periksa hasilnya:

```bash
git log --all --name-only --pretty=format: \
  | grep -Ei '\.(iso|afs|bin)$' \
  || echo 'Tidak ada file game yang tersisa di history'

git count-objects -vH
```

Jika mirror sudah benar, perbarui remote dengan force push yang lebih aman:

```bash
git push --force --all origin
git push --force --tags origin
```

Semua clone lain akan memiliki history berbeda setelah langkah ini. Kontributor perlu melakukan clone ulang atau menyelaraskan branch mereka secara hati-hati. Jika file besar berisi token, password, atau key, kredensial tersebut harus segera dicabut dan dibuat ulang. Menghapus file dari Git tidak membatalkan salinan yang sudah pernah diunduh.

### 1.4 Jangan mengandalkan Git LFS sebagai penghapus history

Git LFS cocok untuk file besar yang memang ingin dipelihara dalam repository. Git LFS tidak otomatis menghapus blob besar yang sudah berada di history biasa. Jika file game tidak boleh dipublikasikan, hapus dulu dari history dengan `git-filter-repo`.

## 2. Struktur direktori yang disarankan

Struktur berikut memisahkan sumber terjemahan, tool pipeline, fixture test, dokumentasi, dan file hasil lokal:

```text
altered-beast-ps2-id/
├── .github/
│   └── workflows/
│       └── ci.yml
├── docs/
│   ├── build.md
│   ├── format-notes.md
│   ├── known-issues.md
│   └── laporan-pembersihan-dan-pipeline-ps2.md
├── fixtures/
│   ├── README.md
│   └── synthetic/
│       ├── sample.afs
│       └── sample.bin
├── src/
│   └── altered_beast_tools/
│       ├── __init__.py
│       ├── afs.py
│       ├── bin_regions.py
│       ├── encoding.py
│       ├── patch.py
│       └── manifest.py
├── tests/
│   ├── test_afs.py
│   ├── test_bin_regions.py
│   ├── test_patch_roundtrip.py
│   └── test_validation.py
├── tools/
│   ├── build.py
│   ├── buat.py
│   ├── buat_patch.py
│   ├── buat_teks.py
│   ├── gambar.py
│   ├── gambar2.py
│   ├── ps2_extract.py
│   └── template.ps1
├── terjemahan/
│   ├── subtitle.txt
│   ├── teks_ensiklopedia.py
│   ├── teks_permainan.py
│   └── teks_sistem.py
├── work/                         # lokal, di-ignore
│   ├── extracted/
│   ├── generated/
│   └── reports/
├── .gitignore
├── LICENSE
├── README.md
├── pyproject.toml
└── requirements-dev.txt
```

File asli game dan hasil ekstraksi sebaiknya berada di luar repository, misalnya:

```text
~/ps2-private/
├── input/
│   └── PAT01.AFS
├── extracted/
├── patched/
└── backups/
```

Nama `fixtures/synthetic/` hanya boleh berisi data buatan kecil untuk test. Jangan memasukkan potongan data game asli ke dalam test fixture.

### Pembagian tanggung jawab

- `src/altered_beast_tools/` berisi library yang dapat diuji.
- `tools/` berisi command-line wrapper dan script build.
- `terjemahan/` berisi sumber terjemahan yang dapat ditinjau manusia.
- `tests/` berisi pengujian tanpa membutuhkan ISO atau AFS game asli.
- `work/` berisi hasil lokal dan selalu di-ignore.
- `docs/` menjelaskan format, offset, alur build, dan known issues.

Project yang masih kecil boleh mempertahankan implementasi di `tools/`. Pemindahan ke `src/` dapat dilakukan setelah test mulai stabil.

## 3. Skrip ekstraksi AFS dan BIN

Skrip [tools/ps2_extract.py](../tools/ps2_extract.py) mendukung dua mode:

1. **AFS standar:** membaca magic `AFS\x00`, tabel offset/size, memvalidasi range, lalu mengekstrak setiap entry.
2. **BIN region:** mengekstrak blok berdasarkan `NAME=OFFSET:SIZE`. Mode ini cocok untuk file seperti `PAT01.AFS` yang memiliki blok diketahui pada offset tetap.

Skrip hanya membaca file input. Skrip tidak mengunduh game, tidak memodifikasi file input, dan tidak menyertakan aset game.

### Ekstraksi AFS

```bash
python tools/ps2_extract.py \
  /path/private/ARCHIVE.AFS \
  work/extracted/archive
```

Hasilnya berisi file seperti berikut:

```text
work/extracted/archive/
├── file_0000.bin
├── file_0001.bin
├── file_0002.bin
└── manifest.json
```

### Ekstraksi region BIN

Gunakan offset dan ukuran yang sudah diverifikasi untuk versi game yang dimiliki:

```bash
python tools/ps2_extract.py \
  /path/private/PAT01.AFS \
  work/extracted/pat01 \
  --format bin \
  --region LANG_ENG=83003392:44032 \
  --region SUBTITLE_USA=83394560:10752 \
  --region SPR01SPR=119130112:1670336 \
  --region GAMEU=278898688:177728
```

Angka heksadesimal juga dapat digunakan:

```bash
python tools/ps2_extract.py PAT01.AFS work/extracted/pat01 \
  --format bin \
  --region LANG_ENG=0x04F18000:0xAC00
```

### Validasi tanpa menulis file

```bash
python tools/ps2_extract.py \
  PAT01.AFS \
  work/extracted/pat01 \
  --format bin \
  --region LANG_ENG=83003392:44032 \
  --dry-run
```

Mode ini mencetak rencana ekstraksi dan hash input, tetapi tidak membuat file hasil.

### Manifest hash

Setiap ekstraksi normal menghasilkan `manifest.json`. Manifest mencatat:

- path input;
- ukuran input;
- SHA-256 input;
- format yang digunakan;
- offset dan ukuran setiap output;
- SHA-256 setiap output.

Manifest membantu membuktikan bahwa pipeline memakai input yang sama dan menghasilkan blok yang sama pada build berikutnya.

## 4. Pipeline kerja yang disarankan

Gunakan alur berikut untuk setiap versi game:

```text
input pribadi
    ↓
validasi hash dan versi
    ↓
ekstraksi ke work/extracted
    ↓
ubah sumber terjemahan
    ↓
build patch ke work/generated
    ↓
buat manifest dan checksum
    ↓
uji pada emulator atau hardware sendiri
    ↓
rilis script patch dan dokumentasi
```

File ISO, AFS, BIN, texture hasil ekstraksi, dan audio hasil ekstraksi tetap berada di luar repository. Repository cukup berisi script, data terjemahan, dokumentasi, test fixture sintetis, dan patch generator.

## 5. Checklist sebelum push

```bash
python -m compileall tools
python tools/ps2_extract.py --help
python tools/check_repository_assets.py
git status --short

git ls-files | grep -Ei '\.(iso|afs|bin|img|gdi|cue|ccd|mds|mdf|dump|elf|xdelta|ips|bps|ppf)$' \
  && echo 'PERIKSA: file game terdeteksi' \
  || echo 'Tidak ada file game yang dilacak'

git log --all --name-only --pretty=format: \
  | grep -Ei '\.(iso|afs|bin|img|gdi|cue|ccd|mds|mdf|dump|elf|xdelta|ips|bps|ppf)$' \
  && echo 'PERIKSA: file game masih ada di history' \
  || echo 'History bersih dari ekstensi game yang dilarang'
```

Jika output pemeriksaan history masih menampilkan file besar, jangan lakukan push biasa. Bersihkan history lebih dulu, lalu informasikan semua kontributor bahwa commit hash telah berubah.

## Kesimpulan

Repository sebaiknya menyimpan logic dan sumber terjemahan, bukan dump game atau hasil ekstraksi. `git-filter-repo` adalah jalur utama untuk menghapus file besar dari seluruh history. Skrip ekstraksi terpisah membuat proses AFS/BIN dapat diulang, diverifikasi dengan SHA-256, dan diuji tanpa menyimpan data game di Git.
