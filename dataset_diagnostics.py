"""
dataset_diagnostics.py
=======================
Script diagnostik untuk mengecek KUALITAS dataset SEE Detector SEBELUM training ulang.

Tujuan: menjawab pertanyaan "apakah data baru yang saya tambahkan benar-benar
memperkuat sinyal pembeda AMAN vs RENTAN, atau malah menambah noise / overlap?"
tanpa harus training model dulu untuk tahu.

Cara pakai:
    python dataset_diagnostics.py path/ke/dataset.csv
    python dataset_diagnostics.py path/ke/dataset.csv --volume-threshold 15

Yang dilakukan script ini (berurutan):
    1. Deteksi & buang baris duplikat berdasarkan extension_id
    2. Cek keseimbangan jumlah kelas AMAN vs RENTAN
    3. Tampilkan distribusi (min/25%/50%/75%/max/mean) tiap fitur per kelas
    4. Hitung AUC univariat tiap fitur terhadap label (seberapa kuat SATU fitur
       saja bisa memisahkan kelas) -> fitur AUC dekat 0.5 = lemah,
       fitur bernilai konstan di semua baris = mati total (tidak berguna bagi RF)
    5. Tabel kuadran: volume traffic (tinggi/rendah) x atribusi content-script
       (ada/tidak) per kelas -> untuk cek apakah tiap kelas sudah representatif
       di kombinasi "ramai-tapi-sah" vs "sunyi-tapi-rentan"
    6. Cek pasangan fitur yang sangat berkorelasi (redundan)

Catatan: script ini TIDAK melatih model apa pun. Ini murni alat pemeriksaan data,
cocok dijalankan tiap kali Anda menambah/mengubah data, sebelum training ulang.
"""

import argparse
import sys
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

# Kolom metadata yang BUKAN fitur model (sesuaikan kalau nama kolom Anda berbeda)
METADATA_COLS = [
    "name", "version", "risk_level", "risk_level_id", "risk_score",
    "see_categories", "http_api_total", "external_domains", "analyzed_at",
]


def load_clean(path: str, label_col: str, id_col: str) -> pd.DataFrame:
    df = pd.read_csv(path)

    if id_col not in df.columns:
        print(f"[!] Kolom id '{id_col}' tidak ditemukan, lewati pengecekan duplikat.")
        return df

    dup_mask = df.duplicated(id_col, keep=False)
    if dup_mask.any():
        print(f"[!] DITEMUKAN {dup_mask.sum()} baris duplikat berdasarkan '{id_col}':")
        print(df.loc[dup_mask, [id_col, label_col]].to_string(index=False))
        df = df.drop_duplicates(id_col, keep="first")
        print(f"[i] Duplikat dibuang (baris pertama dipertahankan). Sisa {len(df)} baris.\n")
    else:
        print(f"[i] Tidak ada duplikat '{id_col}'. Total {len(df)} baris.\n")

    return df


def feature_columns(df: pd.DataFrame, label_col: str, id_col: str) -> list:
    drop_cols = set(METADATA_COLS + [label_col, id_col])
    return [c for c in df.columns if c not in drop_cols and pd.api.types.is_numeric_dtype(df[c])]


def class_balance(df: pd.DataFrame, label_col: str):
    print("=" * 70)
    print("1. KESEIMBANGAN KELAS")
    print("=" * 70)
    counts = df[label_col].value_counts().sort_index()
    total = len(df)
    for lbl, cnt in counts.items():
        print(f"  label={lbl}: {cnt} sampel ({cnt/total*100:.1f}%)")
    ratio = counts.min() / counts.max()
    if ratio < 0.7:
        print(f"  [!] Rasio kelas minor/mayor = {ratio:.2f} -> cukup timpang, "
              f"pertimbangkan class_weight='balanced' atau tambah sampel kelas minoritas.")
    print()


def per_feature_distribution(df: pd.DataFrame, feat_cols: list, label_col: str):
    print("=" * 70)
    print("2. DISTRIBUSI TIAP FITUR PER KELAS")
    print("=" * 70)
    for f in feat_cols:
        desc = df.groupby(label_col)[f].describe()[["min", "25%", "50%", "75%", "max", "mean"]]
        print(f"\n-- {f} --")
        print(desc.to_string())
    print()


def univariate_auc(df: pd.DataFrame, feat_cols: list, label_col: str) -> pd.Series:
    print("=" * 70)
    print("3. KEKUATAN PEMISAHAN TIAP FITUR (AUC univariat terhadap label)")
    print("   0.5 = fitur ini sendirian TIDAK membedakan kelas sama sekali")
    print("   mendekati 0 atau 1 = fitur ini sendirian SANGAT membedakan kelas")
    print("=" * 70)

    y = df[label_col]
    results, constant_feats = {}, []

    for f in feat_cols:
        x = df[f].fillna(0)
        if x.nunique() <= 1:
            constant_feats.append(f)
            continue
        try:
            results[f] = roc_auc_score(y, x)
        except Exception:
            pass

    s = pd.Series(results)
    s_sorted = s.reindex(s.sub(0.5).abs().sort_values(ascending=False).index)
    print(s_sorted.to_string(float_format=lambda v: f"{v:.3f}"))

    if constant_feats:
        print("\n[!] FITUR KONSTAN (nilainya sama persis di SEMUA baris -> mati total,")
        print("    tidak bisa dipakai pohon keputusan manapun untuk split):")
        for f in constant_feats:
            print(f"    - {f}")

    weak = s_sorted[(s_sorted - 0.5).abs() < 0.07]
    if len(weak):
        print("\n[!] FITUR LEMAH (AUC mendekati 0.5, pertimbangkan investigasi lebih lanjut")
        print("    -- apakah definisinya perlu direvisi, atau memang belum cukup data):")
        print(weak.to_string(float_format=lambda v: f"{v:.3f}"))
    print()
    return s_sorted


def volume_attribution_quadrants(
    df: pd.DataFrame,
    label_col: str,
    volume_col: str,
    attrib_col: str,
    volume_threshold: float,
):
    print("=" * 70)
    print(f"4. KUADRAN VOLUME ({volume_col} > {volume_threshold}) x ATRIBUSI ({attrib_col} > 0)")
    print("=" * 70)
    if volume_col not in df.columns or attrib_col not in df.columns:
        print(f"  [!] Kolom '{volume_col}' atau '{attrib_col}' tidak ditemukan, lewati.\n")
        return

    tmp = df.copy()
    tmp["_vol"] = np.where(tmp[volume_col] > volume_threshold, "tinggi", "rendah")
    tmp["_attr"] = np.where(tmp[attrib_col] > 0, "cs>0", "cs=0")
    tab = pd.crosstab([tmp[label_col], tmp["_vol"]], tmp["_attr"])
    print(tab.to_string())
    print()
    print("  Baca tabel ini untuk cek apakah tiap kelas SUDAH punya variasi kombinasi")
    print("  'ramai tapi bukan dari content script' (service worker ramai = wajar)")
    print("  vs 'sunyi tapi tetap dari content script' (SEE yang pelan-pelan).")
    print("  Sel yang kosong / isinya <3 adalah 'lubang' yang sebaiknya diisi sampel baru.\n")


def correlation_check(df: pd.DataFrame, feat_cols: list, threshold: float):
    print("=" * 70)
    print(f"5. PASANGAN FITUR SANGAT BERKORELASI (|r| > {threshold}) -> potensi redundan")
    print("=" * 70)
    corr = df[feat_cols].corr().abs()
    pairs = []
    for i in range(len(feat_cols)):
        for j in range(i + 1, len(feat_cols)):
            r = corr.iloc[i, j]
            if pd.notna(r) and r > threshold:
                pairs.append((feat_cols[i], feat_cols[j], r))

    if pairs:
        for a, b, r in sorted(pairs, key=lambda x: -x[2]):
            print(f"  {a}  <->  {b}   r={r:.3f}")
        print("\n  Fitur yang sangat berkorelasi tidak merusak Random Forest secara fatal,")
        print("  tapi kalau dua fitur nyaris identik, pertimbangkan simpan salah satu saja")
        print("  demi interpretasi feature importance yang lebih jelas.")
    else:
        print("  (tidak ada pasangan fitur dengan korelasi di atas ambang batas)")
    print()


def main():
    parser = argparse.ArgumentParser(description="Diagnostik kualitas dataset SEE Detector")
    parser.add_argument("csv_path", help="Path ke file dataset CSV (mis. dataset_v13_merged.csv)")
    parser.add_argument("--label-col", default="label")
    parser.add_argument("--id-col", default="extension_id")
    parser.add_argument("--volume-col", default="dyn_total_reqs",
                         help="Kolom volume traffic untuk tabel kuadran (default: dyn_total_reqs)")
    parser.add_argument("--attrib-col", default="dyn_cs_reqs",
                         help="Kolom atribusi content-script untuk tabel kuadran (default: dyn_cs_reqs)")
    parser.add_argument("--volume-threshold", type=float, default=10,
                         help="Ambang batas 'traffic tinggi' untuk tabel kuadran (default: 10)")
    parser.add_argument("--corr-threshold", type=float, default=0.9,
                         help="Ambang batas korelasi dianggap redundan (default: 0.9)")
    args = parser.parse_args()

    df = load_clean(args.csv_path, args.label_col, args.id_col)

    if args.label_col not in df.columns:
        sys.exit(f"[x] Kolom label '{args.label_col}' tidak ditemukan di {args.csv_path}")

    feat_cols = feature_columns(df, args.label_col, args.id_col)
    print(f"[i] {len(feat_cols)} fitur numerik terdeteksi untuk dianalisis.\n")

    class_balance(df, args.label_col)
    per_feature_distribution(df, feat_cols, args.label_col)
    univariate_auc(df, feat_cols, args.label_col)
    volume_attribution_quadrants(
        df, args.label_col, args.volume_col, args.attrib_col, args.volume_threshold
    )
    correlation_check(df, feat_cols, args.corr_threshold)

    print("=" * 70)
    print("SELESAI. Jalankan ulang script ini setiap kali dataset berubah,")
    print("sebelum training ulang model.")
    print("=" * 70)


if __name__ == "__main__":
    main()
