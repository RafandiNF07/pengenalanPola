# Pengelompokan Akor Gitar Akustik — Chroma-CQT + K-Means

Laporan tugas Pengenalan Pola: menguji apakah fitur chroma dari Constant-Q Transform (CQT)
cukup untuk mengelompokkan enam akor gitar akustik (A, Am, D, Dm, E, Em) dengan K-Means
yang unsupervised.

- Dataset: 104 berkas WAV (48 kHz stereo, satu genjrengan satu akor per berkas).
- Fitur: CQT 84 bin → log1p(1000·power) → chroma 12 pitch class → rata-rata temporal → L2.
- Hasil utama: accuracy pasca-Hungarian 99,04% (103/104), ARI 0,976, NMI 0,979;
  holdout berulang 30 kali turun ke 0,8656 ± 0,1274 (generalisation belum stabil).

## Cara menjalankan

```bash
.venv/bin/python scripts/check_data.py
.venv/bin/python scripts/extract_features.py
.venv/bin/python scripts/cluster_kmeans.py
.venv/bin/python scripts/holdout_clustering.py
.venv/bin/python scripts/hitung_prf1.py
.venv/bin/python scripts/stabilitas_kmeans.py
```

## Isi repo

- `laporan_final/` — laporan PDF/DOCX/XLSX (hasil utama yang dinilai).
- `koding/` — salinan script pipeline.
- `figures/` — dua grafik hasil (elbow/silhouette, stabilitas ARI).
- `data/` — CSV ringkasan (tanpa dump intermediate).

## Referensi

Daftar pustaka lengkap pada laporan dan DOI pada `laporan_final/`.
Paper berlisensi tidak di-host ulang; cukup kutip DOI-nya.
