"""Pemeriksaan data rekaman: durasi, sample rate, channel, peak/clipping.

Jalankan dari folder peper:
    .venv/bin/python scripts/check_data.py
"""
from pathlib import Path

import librosa
import numpy as np
import pandas as pd
import soundfile as sf

RECORD_DIR = Path(__file__).resolve().parent.parent.parent / "record"
OUT_CSV = Path(__file__).resolve().parent.parent / "hasil" / "data_check.csv"

rows = []
for p in sorted(RECORD_DIR.glob("*/*.wav")):
    info = sf.info(p)
    y, sr = librosa.load(p, sr=None, mono=True)
    peak = float(np.abs(y).max())
    rows.append({
        "chord": p.parent.name,
        "file": p.name,
        "sr": info.samplerate,
        "channels": info.channels,
        "duration_s": round(info.duration, 3),
        "peak": round(peak, 3),
        "clipped": peak >= 0.999,
    })

df = pd.DataFrame(rows)
OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT_CSV, index=False)
print(df.to_string(index=False))
print()

summary = (
    df.groupby("chord")
    .agg(
        n=("file", "size"),
        dur_min=("duration_s", "min"),
        dur_mean=("duration_s", "mean"),
        dur_max=("duration_s", "max"),
        clipped=("clipped", "sum"),
    )
    .round(2)
)
print(summary)
print()
print(f"Total file: {len(df)} | Hasil detail tersimpan di {OUT_CSV}")
