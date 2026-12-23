# Struktur project

Repository menyimpan source script, sumber terjemahan, dokumentasi, dan test sintetis. File game dan hasil ekstraksi tetap berada di luar repository.

```text
.
├── docs/              # dokumentasi build, format, dan troubleshooting
├── tests/             # test tanpa aset game asli
├── tools/             # command-line tools dan script build
├── terjemahan/        # sumber terjemahan yang dapat ditinjau
├── .gitignore
├── LICENSE
└── README.md
```

Folder lokal berikut diabaikan oleh Git:

```text
work/                  # hasil ekstraksi dan hasil build lokal
build/                 # file sementara pipeline
output/                # hasil patch lokal
```

`tools/ps2_extract.py` dan `tools/ps2_repack.py` memakai fixture sintetis pada `tests/`. Test tidak membutuhkan ISO, AFS, BIN, atau aset game asli.
