"""Clustering K-means pada matriks fitur chroma (104 x 12).

Tahapan:
  1. muat features.csv (sudah L2-normalized)
  2. elbow method: inertia untuk k = 2..10
  3. silhouette score untuk k = 2..10
  4. K-means k=6 -> evaluasi terhadap label asli:
     - Hungarian matching untuk menyamakan nomor klaster dengan label akor
     - confusion matrix, accuracy, purity, Adjusted Rand Index (ARI), NMI
     - metrik disimpan ke cluster_metrics.csv dan cluster_metrics_k.csv
  5. visualisasi PCA 2D (warna = label asli vs klaster)

Jalankan dari folder peper:
    .venv/bin/python scripts/cluster_kmeans.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import (adjusted_rand_score, normalized_mutual_info_score,
                             silhouette_score)

SCRIPT_DIR = Path(__file__).resolve().parent
OUT_DIR = SCRIPT_DIR.parent / "hasil"
FIG_DIR = OUT_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

PITCH_CLASSES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
K_MIN, K_MAX = 2, 10
K_FINAL = 6


def main():
    df = pd.read_csv(OUT_DIR / "features.csv")
    X = df[PITCH_CLASSES].to_numpy()
    y_true = df["chord"].to_numpy()
    files = df["file"].to_numpy()
    rec_ids = df["rec_id"].to_numpy()

    # ---- elbow + silhouette ----
    ks = list(range(K_MIN, K_MAX + 1))
    inertias, silhouettes = [], []
    for k in ks:
        km = KMeans(n_clusters=k, n_init=20, random_state=0).fit(X)
        inertias.append(km.inertia_)
        silhouettes.append(silhouette_score(X, km.labels_))

    pd.DataFrame({"k": ks, "inertia": inertias,
                  "silhouette": silhouettes}).to_csv(
        OUT_DIR / "cluster_metrics_k.csv", index=False)

    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].plot(ks, inertias, "o-")
    ax[0].set(xlabel="k", ylabel="Inertia (WCSS)", title="Elbow method")
    ax[1].plot(ks, silhouettes, "o-")
    ax[1].set(xlabel="k", ylabel="Silhouette score", title="Silhouette")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "elbow_silhouette.png", dpi=150)
    print("Elbow & silhouette tersimpan di hasil/figures/elbow_silhouette.png\n")
    for k, ine, sil in zip(ks, inertias, silhouettes):
        print(f"k={k:2d}  inertia={ine:8.3f}  silhouette={sil:+.3f}")

    # ---- K-means k=6 + evaluasi ----
    km = KMeans(n_clusters=K_FINAL, n_init=20, random_state=0).fit(X)
    y_cluster = km.labels_

    cm = np.zeros((K_FINAL, K_FINAL), dtype=int)
    classes = sorted(set(y_true))
    for i, cl in enumerate(y_cluster):
        cm[cl, classes.index(y_true[i])] += 1

    # Hungarian matching: klaster -> label akor
    row_ind, col_ind = linear_sum_assignment(-cm)
    mapping = {r: classes[c] for r, c in zip(row_ind, col_ind)}
    y_pred = np.array([mapping[c] for c in y_cluster])

    # confusion matrix terurut sesuai label
    cm_sorted = np.zeros((K_FINAL, K_FINAL), dtype=int)
    for t, p in zip(y_true, y_pred):
        cm_sorted[classes.index(t), classes.index(p)] += 1

    accuracy = (y_true == y_pred).mean()
    purity = cm.max(axis=1).sum() / cm.sum()
    ari = adjusted_rand_score(y_true, y_cluster)
    nmi = normalized_mutual_info_score(y_true, y_cluster)

    pd.DataFrame([
        {"metric": "accuracy", "value": accuracy},
        {"metric": "purity", "value": purity},
        {"metric": "ari", "value": ari},
        {"metric": "nmi", "value": nmi},
    ]).to_csv(OUT_DIR / "cluster_metrics.csv", index=False)

    cm_df = pd.DataFrame(cm_sorted, index=classes, columns=classes)
    cm_df.to_csv(OUT_DIR / "confusion_matrix.csv")
    print(f"\n{'='*60}")
    print(f"K-means k={K_FINAL}  ->  pemetaan klaster: {mapping}")
    print(f"accuracy (setelah matching): {accuracy:.3f}")
    print(f"purity                       : {purity:.3f}")
    print(f"Adjusted Rand Index (ARI)    : {ari:.3f}")
    print(f"Normalized Mutual Info (NMI) : {nmi:.3f}")
    print(f"\nConfusion matrix (baris = label asli, kolom = prediksi klaster):\n")
    print(cm_df.to_string())
    print(f"\nUkuran tiap klaster: "
          f"{dict(zip(*np.unique(y_cluster, return_counts=True)))}")

    # centroid per klaster (dinamai sesuai hasil matching)
    print("\nCentroid tiap klaster (12 pitch class, terurut akor):")
    for r in row_ind:
        chord = mapping[r]
        cen = km.cluster_centers_[r]
        top3 = sorted(zip(PITCH_CLASSES, cen), key=lambda x: -x[1])[:3]
        print(f"  klaster {r} (= {chord:>3}): top-3 = "
              f"{', '.join(f'{n}:{v:.3f}' for n, v in top3)}")

    # simpan hasil per file
    out = pd.DataFrame({"chord": y_true, "file": files, "rec_id": rec_ids,
                        "cluster": y_cluster, "prediksi": y_pred})
    out["benar"] = out["chord"] == out["prediksi"]
    out.to_csv(OUT_DIR / "cluster_results.csv", index=False)

    # ---- PCA 2D ----
    pca = PCA(n_components=2, random_state=0).fit(X)
    Z = pca.transform(X)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.5))
    for lbl in classes:
        m = y_true == lbl
        ax[0].scatter(Z[m, 0], Z[m, 1], label=lbl, s=25, alpha=0.8)
    ax[0].set_title("Warna = label asli")
    for lbl in classes:
        m = y_pred == lbl
        ax[1].scatter(Z[m, 0], Z[m, 1], label=lbl, s=25, alpha=0.8)
    ax[1].set_title("Warna = hasil K-means")
    for a in ax:
        a.set_xlabel(f"PC1 ({pca.explained_variance_ratio_[0]:.0%})")
        a.set_ylabel(f"PC2 ({pca.explained_variance_ratio_[1]:.0%})")
        a.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "pca_clusters.png", dpi=150)
    print("\nPCA 2D tersimpan di hasil/figures/pca_clusters.png")
    print("Hasil per file tersimpan di hasil/cluster_results.csv")


if __name__ == "__main__":
    main()
