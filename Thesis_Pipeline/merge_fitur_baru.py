import os
import pandas as pd

base_dir = r"E:\Kuliah\Skripsi\Semhas\extension\see-detector"
hasil_dir = os.path.join(base_dir, "Hasil_Analisis_Baru")

def build_features(df_statis, df_dinamis, label):
    # Aggregasi data dinamis per ekstensi
    # Jika df_dinamis kosong (misal belum run), kita return df_statis dengan nilai dinamis 0
    if df_dinamis is None or df_dinamis.empty:
        df_feat = df_statis.copy()
        df_feat['dyn_total_reqs'] = 0
        df_feat['cat_UProf'] = 0
        df_feat['cat_CE'] = 0
        df_feat['cat_UReq'] = 0
        df_feat['label'] = label
        return df_feat
        
    dyn_agg = df_dinamis.groupby('extension_id').agg(
        dyn_total_reqs=('url', 'count'),
        dyn_unauth_reqs=('is_unauthorized_domain', lambda x: x.sum() if pd.api.types.is_numeric_dtype(x) else (x == True).sum()),
        dyn_post_reqs=('method', lambda x: (x.str.upper() == 'POST').sum()),
        dyn_unique_domains=('domain', 'nunique')
    ).reset_index()
    
    # Gabungkan (Merge) Statis + Dinamis (Left join agar ekstensi pasif tetap masuk dengan nilai NaN -> 0)
    df_merged = pd.merge(df_statis, dyn_agg, on='extension_id', how='left')
    df_merged.fillna(0, inplace=True)
    df_merged['label'] = label
    
    # Mapping sederhana sub-kategori (cat_*) berdasarkan evidence summary (jika ada)
    # Ini bisa disesuaikan dengan logika feature engineering asli Anda
    # ...
    
    return df_merged

if __name__ == "__main__":
    print("[*] Memulai Penggabungan Fitur (Statis + Dinamis)...")
    
    # Paths
    statis_aman_csv = os.path.join(hasil_dir, "Statis", "statis_aman_41.csv")
    statis_rentan_csv = os.path.join(hasil_dir, "Statis", "statis_rentan_49.csv")
    
    dyn_aman_csv = os.path.join(base_dir, "Hasil_Analisis_Kandidat_Ekstensi", "dynamic_traffic_41_aman.csv")
    dyn_rentan_csv = os.path.join(hasil_dir, "Dinamis", "dynamic_traffic_49_rentan.csv")
    
    # Load Statis
    df_stat_aman = pd.read_csv(statis_aman_csv) if os.path.exists(statis_aman_csv) else pd.DataFrame()
    df_stat_rentan = pd.read_csv(statis_rentan_csv) if os.path.exists(statis_rentan_csv) else pd.DataFrame()
    
    # Load Dinamis
    df_dyn_aman = pd.read_csv(dyn_aman_csv) if os.path.exists(dyn_aman_csv) else None
    df_dyn_rentan = pd.read_csv(dyn_rentan_csv) if os.path.exists(dyn_rentan_csv) else None
    
    if not os.path.exists(dyn_rentan_csv):
        print(f"[!] PERINGATAN: Data traffic dinamis rentan ({dyn_rentan_csv}) belum ada.")
        print("    Fitur dinamis untuk ekstensi rentan akan bernilai 0.")
        
    # Build Features
    feat_aman = build_features(df_stat_aman, df_dyn_aman, label='Aman')
    feat_rentan = build_features(df_stat_rentan, df_dyn_rentan, label='Rentan')
    
    # Gabungkan
    df_final = pd.concat([feat_aman, feat_rentan], ignore_index=True)
    
    # Simpan
    out_dir = os.path.join(hasil_dir, "Dataset_Final")
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, "dataset_tambahan_90_features.csv")
    df_final.to_csv(out_file, index=False)
    
    print(f"[V] Penggabungan Selesai! Shape dataset baru: {df_final.shape}")
    print(f"[V] File tersimpan di: {out_file}")
