"""Ekstraksi fitur: CQT -> chroma -> 1 vektor 12 dimensi per rekaman.

Pipeline per file:
  1. load mono, resample ke SR (22050 Hz)
  2. trim senyap awal/akhir (top_db=30)
  3. posisi genjrengan = puncak energi RMS terhalus pada 3 detik pertama
     (klik tombol record/stop bersifat impulsif sehingga tidak memenangkan
     argmax setelah smoothing), lalu ambil window tetap WINDOW_SEC
  4. CQT: 84 bin (7 oktaf x 12), fmin = C1 (32.7 Hz)
  5. kompresi logaritmik energi: log1p(1000 * |CQT|^2) -> mengangkat
     energi nada lemah (terutama nada ketiga pembeda mayor/minor yang
     hanya ada di satu senar)
  6. lipat 84 bin ke 12 pitch class dengan window kotak (tanpa bleed
     ke pitch class tetangga), rata-ratakan sepanjang waktu
  7. normalisasi L2 agar sebanding antar rekaman

Hasil (di folder hasil/):
  - features.csv      : matriks fitur (104 x 15: chord + file + rec_id
                         + 12 pitch class)
  - templates.csv     : chroma rata-rata per akor (6 x 12)
  - extraction_info.csv: timing tiap file dalam detik
                         (durasi_file_s, trim_mulai_s, trim_selesai_s,
                         genjreng_di_trim_s, genjreng_di_file_s,
                         window_mulai_s, window_selesai_s, n_frames,
                         segmen_wav)
  - segments/         : potongan 1,5 detik yang dipakai CQT, sudah di-trim
                         dan di-window (satu WAV per rekaman)
  - tahapan/          : hasil tiap tahap per rekaman (9 CSV per rekaman):
                         01_cqt_real, 02_cqt_imajiner, 03_magnitudo,
                         04_power, 05_log1p, 06_pelipatan_12_kelas,
                         07_rata_rata_waktu, 08_normalisasi_l2,
                         09_ringkasan

Jalankan dari folder peper:
    .venv/bin/python scripts/extract_features.py
"""
from pathlib import Path
import re

import librosa
import numpy as np
import pandas as pd
import soundfile as sf

SR = 22050
HOP = 512
WINDOW_SEC = 1.5
TRIM_DB = 30
FMIN = librosa.note_to_hz("C1")
N_BINS = 84
LOG_ETA = 1000.0
PITCH_CLASSES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# Matriks pelipatan 84 bin CQT -> 12 pitch class (window kotak, tanpa bleed)
CHROMA_MAP = librosa.filters.cq_to_chroma(
    N_BINS, bins_per_octave=12, n_chroma=12, fmin=FMIN
)

RECORD_DIR = Path(__file__).resolve().parent.parent.parent / "record"
OUT_DIR = Path(__file__).resolve().parent.parent / "hasil"
OUT_FEAT = OUT_DIR / "features.csv"
OUT_TEMPLATES = OUT_DIR / "templates.csv"
OUT_INFO = OUT_DIR / "extraction_info.csv"
OUT_SEG = OUT_DIR / "segments"
OUT_STAGE = OUT_DIR / "tahapan"


def safe_stem(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("_")


def simpan_tahapan(path: Path, rec_name: str, C, S_pow, S_log, chroma,
                   v_mean, l2_norm, v_hat, info: dict) -> None:
    """Simpan hasil tiap tahap ekstraksi untuk satu rekaman ke CSV."""
    out = OUT_STAGE / rec_name
    out.mkdir(parents=True, exist_ok=True)

    n_bins, n_frames = C.shape
    frame_cols = [f"frame_{t}" for t in range(n_frames)]
    notes = [f"{PITCH_CLASSES[k % 12]}{k // 12 + 1}" for k in range(n_bins)]
    freqs = FMIN * 2 ** (np.arange(n_bins) / 12)

    def tulis_matriks(nama: str, arr) -> None:
        df = pd.DataFrame({"bin": np.arange(n_bins), "note": notes,
                           "freq_hz": freqs})
        for t, col in enumerate(frame_cols):
            df[col] = arr[:, t]
        df.to_csv(out / f"{nama}.csv", index=False, float_format="%.9g")

    tulis_matriks("01_cqt_real", C.real)
    tulis_matriks("02_cqt_imajiner", C.imag)
    tulis_matriks("03_magnitudo", np.abs(C))
    tulis_matriks("04_power", S_pow)
    tulis_matriks("05_log1p", S_log)

    df = pd.DataFrame({"pitch_class": PITCH_CLASSES})
    for t, col in enumerate(frame_cols):
        df[col] = chroma[:, t]
    df.to_csv(out / "06_pelipatan_12_kelas.csv", index=False,
              float_format="%.9g")

    pd.DataFrame({"pitch_class": PITCH_CLASSES,
                  "rata_rata_waktu": v_mean}).to_csv(
        out / "07_rata_rata_waktu.csv", index=False, float_format="%.9g")

    pd.DataFrame({"pitch_class": PITCH_CLASSES,
                  "normalisasi_l2": v_hat}).to_csv(
        out / "08_normalisasi_l2.csv", index=False, float_format="%.9g")

    ringkasan = {"file": path.name, "chord": path.parent.name, **info}
    pd.DataFrame({"parameter": list(ringkasan),
                  "nilai": list(ringkasan.values())}).to_csv(
        out / "09_ringkasan.csv", index=False)


def extract_one(path: Path):
    y, sr = librosa.load(path, sr=SR, mono=True)
    durasi_file_s = len(y) / sr
    y, trim_idx = librosa.effects.trim(y, top_db=TRIM_DB)
    trim_start, trim_end = int(trim_idx[0]), int(trim_idx[1])

    # Posisi genjrengan = puncak energi RMS terhalus pada 3 detik pertama.
    # Klik tombol record/stop bersifat impulsif sehingga energinya hilang
    # setelah smoothing; genjrengan 6 senar adalah kejadian berenergi
    # tertinggi yang berkelanjutan.
    rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=HOP)[0]
    n_lim = min(len(rms), int(3.0 * sr / HOP))
    rms = rms[:n_lim]
    rms = np.convolve(rms, np.ones(5) / 5, mode="same")
    start = max(0, int(np.argmax(rms)) * HOP - HOP // 2)

    win = int(WINDOW_SEC * sr)
    seg = y[start : start + win]
    if len(seg) < win:
        seg = np.pad(seg, (0, win - len(seg)))

    rec_name = f"{path.parent.name}_{safe_stem(path.stem)}"
    seg_name = f"{rec_name}.wav"
    sf.write(OUT_SEG / seg_name, seg, sr)

    C = librosa.cqt(
        y=seg, sr=sr, hop_length=HOP, fmin=FMIN,
        n_bins=N_BINS, bins_per_octave=12,
    )                                            # (84, T) kompleks
    S_pow = np.abs(C) ** 2                        # (84, T) energi
    S_log = np.log1p(LOG_ETA * S_pow)             # (84, T) kompresi log
    chroma = CHROMA_MAP @ S_log                   # (12, T) lipat ke pitch class
    v_mean = chroma.mean(axis=1)
    l2_norm = float(np.linalg.norm(v_mean))
    v = v_mean / (l2_norm + 1e-12)                # normalisasi L2

    genjreng_di_trim_s = start / sr
    genjreng_di_file_s = (trim_start + start) / sr
    info = {
        "durasi_file_s": round(durasi_file_s, 3),
        "trim_mulai_s": round(trim_start / sr, 3),
        "trim_selesai_s": round(trim_end / sr, 3),
        "genjreng_di_trim_s": round(genjreng_di_trim_s, 3),
        "genjreng_di_file_s": round(genjreng_di_file_s, 3),
        "window_mulai_s": round(genjreng_di_file_s, 3),
        "window_selesai_s": round(genjreng_di_file_s + WINDOW_SEC, 3),
        "sisa_setelah_genjreng_s": round(
            max(0.0, (trim_end - (trim_start + start)) / sr), 3),
        "n_frames": chroma.shape[1],
        "l2_norm": round(l2_norm, 6),
        "segmen_wav": f"segments/{seg_name}",
        "folder_tahapan": f"tahapan/{rec_name}",
    }
    simpan_tahapan(path, rec_name, C, S_pow, S_log, chroma,
                   v_mean, l2_norm, v, info)
    return v, info


def main():
    OUT_SEG.mkdir(parents=True, exist_ok=True)
    OUT_STAGE.mkdir(parents=True, exist_ok=True)
    files = sorted(RECORD_DIR.glob("*/*.wav"))
    rows, infos = [], []
    for p in files:
        v, info = extract_one(p)
        rows.append({
            "chord": p.parent.name,
            "file": p.name,
            "rec_id": f"{p.parent.name}_{safe_stem(p.stem)}",
            **dict(zip(PITCH_CLASSES, v)),
        })
        infos.append({"chord": p.parent.name, "file": p.name, **info})

    X = pd.DataFrame(rows)
    X.to_csv(OUT_FEAT, index=False)
    pd.DataFrame(infos).to_csv(OUT_INFO, index=False)

    templates = X.groupby("chord")[PITCH_CLASSES].mean()
    templates.to_csv(OUT_TEMPLATES)

    print(f"Matriks fitur: {X.shape[0]} baris x {X.shape[1]} kolom "
          f"(chord + file + rec_id + {len(PITCH_CLASSES)} pitch class)")
    print(f"\n-- 5 baris pertama features.csv --\n{X.head().round(3).to_string(index=False)}")
    print(f"\n-- Chroma rata-rata per akor (template) --\n{templates.round(3).to_string()}")
    print(f"\nTersimpan: {OUT_FEAT.name}, {OUT_TEMPLATES.name}, {OUT_INFO.name}")
    info_df = pd.DataFrame(infos)
    timing_cols = ["chord", "file", "durasi_file_s", "trim_mulai_s",
                   "trim_selesai_s", "genjreng_di_file_s", "window_mulai_s",
                   "window_selesai_s"]
    print(f"\n-- Contoh timing 5 file pertama (detik) --\n"
          f"{info_df[timing_cols].head().to_string(index=False)}")
    print(f"\n{len(info_df)} potongan 1,5 detik (ter-trim + ter-window) "
          f"tersimpan di {OUT_SEG}")
    print(f"{len(info_df)} folder tahapan (9 CSV per rekaman: CQT real, "
          f"CQT imajiner, magnitudo, power, log1p, pelipatan 12 kelas, "
          f"rata-rata waktu, normalisasi L2, ringkasan) tersimpan di "
          f"{OUT_STAGE}")
    print("Keterangan: trim_mulai_s/trim_selesai_s = bagian audio yang "
          "dipertahankan pada timeline file asli; genjreng_di_trim_s = "
          "posisi genjrengan pada audio ter-trim; genjreng_di_file_s = "
          "posisi genjrengan pada file asli.")


if __name__ == "__main__":
    main()
