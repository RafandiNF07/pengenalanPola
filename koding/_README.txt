KODING PIPELINE CHROMA-CQT + K-MEANS
====================================

Folder ini berisi salinan utuh (tanpa perubahan isi) dari script pipeline
yang dipakai pada laporan. Salinan dibuat oleh:
    terbaruFolder/01_scripts_baru/make_koding_pisah.py

Daftar file
-----------
1. check_data.py       - cek durasi, sample rate, channel, peak/clipping rekaman
2. extract_features.py  - CQT -> chroma -> 1 vektor 12 dimensi per rekaman
3. cluster_kmeans.py    - elbow/silhouette k=2..10, K-Means k=6, evaluasi

Urutan eksekusi: check_data.py -> extract_features.py -> cluster_kmeans.py.
`cluster_kmeans.py` membaca `hasil/features.csv` yang dihasilkan oleh
`extract_features.py`.

Bila ingin menjalankan salinan di folder ini, salin ketiga file ke
`scripts/` terlebih dahulu, atau sesuaikan path `RECORD_DIR`/`OUT_DIR`
di dalam script (isi script sengaja tidak diubah di arsip ini).

Versi library
-------------
Lingkungan virtual proyek (`.venv`) yang dipakai saat eksekusi:

    Python       3.14.10
    scikit-learn 1.9.1
    SciPy        1.18.1
    pandas       3.0.6

Diverifikasi langsung dari `.venv/bin/python`:
    python -c "import sys, sklearn, scipy, pandas; print(sys.version); \
               print(sklearn.__version__, scipy.__version__, pandas.__version__)"

Catatan hasil
-------------
Koding inilah yang menghasilkan:
  - matriks fitur 104 x 12 pitch class (`hasil/features.csv`);
  - K-Means dengan k=6 (jumlah akor yang diklasifikasikan), `random_state=0`,
    `n_init=20`;
  - inertia k=6 = 0.699344, accuracy = 0.9904, ARI = 0.9762, NMI = 0.9793

