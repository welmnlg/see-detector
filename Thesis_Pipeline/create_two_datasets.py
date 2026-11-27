import os
import pandas as pd
import re
import numpy as np

base_dir = r"E:\Kuliah\Skripsi\Semhas\extension\see-detector"
hasil_dir = os.path.join(base_dir, "Hasil_Analisis_Baru")

def clean_id(x):
    x_str = str(x)
    m = re.search(r'__([a-p]{32})_', x_str)
    return m.group(1) if m else x_str

def build_features(df_statis, df_dinamis, label):
    df_statis['clean_id'] = df_statis['extension_id'].apply(clean_id)
    if df_dinamis is None or df_dinamis.empty:
        df_feat = df_statis.copy()
        for col in ['dyn_total_reqs', 'dyn_post_reqs', 'dyn_unauth_reqs', 'dyn_unique_domains']:
            df_feat[col] = 0
        df_feat['label'] = label
        return df_feat
        
    df_dinamis['clean_id'] = df_dinamis['extension_id'].apply(clean_id)
    dyn_agg = df_dinamis.groupby('clean_id').agg(
        dyn_total_reqs=('url', 'count'),
        dyn_unauth_reqs=('is_unauthorized_domain', lambda x: x.sum() if pd.api.types.is_numeric_dtype(x) else (x == True).sum()),
        dyn_post_reqs=('method', lambda x: (x.str.upper() == 'POST').sum()),
        dyn_unique_domains=('domain', 'nunique')
    ).reset_index()
    
    df_merged = pd.merge(df_statis, dyn_agg, on='clean_id', how='left')
    df_merged.fillna(0, inplace=True)
    df_merged['label'] = label
    return df_merged

if __name__ == "__main__":
    print("[*] Membangun Dataset Percobaan 1 & Percobaan 2...")
    np.random.seed(42)
    
    # 1. Load Data Lama
    df_old = pd.read_csv(os.path.join(base_dir, "Thesis_Pipeline", "results", "dataset_v12_raw.csv"))
    
    # 2. Load Data Statis Baru
    df_stat_aman = pd.read_csv(os.path.join(hasil_dir, "Statis", "statis_aman_41.csv"))
    df_stat_rentan = pd.read_csv(os.path.join(hasil_dir, "Statis", "statis_rentan_49.csv"))
    
    # 3. Load Data Dinamis Baru
    dyn_aman_csv = os.path.join(base_dir, "Hasil_Analisis_Kandidat_Ekstensi", "dynamic_traffic_41_aman.csv")
    dyn_rentan_csv = os.path.join(hasil_dir, "Dinamis", "dynamic_traffic_49_rentan.csv")
    df_dyn_aman = pd.read_csv(dyn_aman_csv) if os.path.exists(dyn_aman_csv) else None
    df_dyn_rentan = pd.read_csv(dyn_rentan_csv) if os.path.exists(dyn_rentan_csv) else None

    # Ekstrak Fitur 90 Ekstensi Baru (Gunakan label 0 untuk Aman, 1 untuk Rentan)
    feat_aman = build_features(df_stat_aman, df_dyn_aman, label=0)
    feat_rentan = build_features(df_stat_rentan, df_dyn_rentan, label=1)
    
    feat_aman.drop(columns=['extension_id'], inplace=True, errors='ignore')
    feat_aman.rename(columns={'clean_id': 'extension_id'}, inplace=True)
    feat_rentan.drop(columns=['extension_id'], inplace=True, errors='ignore')
    feat_rentan.rename(columns={'clean_id': 'extension_id'}, inplace=True)

    out_dir = os.path.join(hasil_dir, "Dataset_Final")
    os.makedirs(out_dir, exist_ok=True)

    # PERCOBAAN 1
    df_percobaan1 = pd.concat([df_old, feat_aman, feat_rentan], ignore_index=True)
    df_percobaan1.fillna(0, inplace=True)
    out_1 = os.path.join(out_dir, "Dataset_Percobaan1.csv")
    df_percobaan1.to_csv(out_1, index=False)
    print(f"[V] PERCOBAAN 1 berhasil dibuat. Total Data: {len(df_percobaan1)} (Rentan/1: {len(df_percobaan1[df_percobaan1['label']==1])}, Aman/0: {len(df_percobaan1[df_percobaan1['label']==0])})")

    # PERCOBAAN 2
    feat_rentan_aktif = feat_rentan[feat_rentan['dyn_total_reqs'] > 0].copy()
    if len(feat_rentan_aktif) >= 23:
        feat_rentan_aktif = feat_rentan_aktif.sample(n=23, random_state=42)
        
    feat_aman_aktif = feat_aman[feat_aman['dyn_total_reqs'] > 0].copy()
    if len(feat_aman_aktif) >= 15:
        feat_aman_aktif = feat_aman_aktif.sample(n=15, random_state=42)
        
    df_percobaan2 = pd.concat([df_old, feat_aman_aktif, feat_rentan_aktif], ignore_index=True)
    df_percobaan2.fillna(0, inplace=True)
    out_2 = os.path.join(out_dir, "Dataset_Percobaan2.csv")
    df_percobaan2.to_csv(out_2, index=False)
    
    print(f"[V] PERCOBAAN 2 berhasil dibuat. Total Data: {len(df_percobaan2)} (Rentan/1: {len(df_percobaan2[df_percobaan2['label']==1])}, Aman/0: {len(df_percobaan2[df_percobaan2['label']==0])})")
