import os
import pandas as pd
import re

base_dir = r"E:\Kuliah\Skripsi\Semhas\extension\see-detector"
hasil_dir = os.path.join(base_dir, "Hasil_Analisis_Baru")

def clean_id(x):
    # Membersihkan nama folder menjadi 32-karakter ID Chrome
    x_str = str(x)
    m = re.search(r'__([a-p]{32})_', x_str)
    if m:
        return m.group(1)
    # Jika tidak ada pola, kembalikan x apa adanya
    return x_str

def build_features(df_statis, df_dinamis, label):
    # Bersihkan ID di kedua dataframe
    df_statis['clean_id'] = df_statis['extension_id'].apply(clean_id)
    
    if df_dinamis is None or df_dinamis.empty:
        df_feat = df_statis.copy()
        df_feat['dyn_total_reqs'] = 0
        df_feat['dyn_post_reqs'] = 0
        df_feat['dyn_unauth_reqs'] = 0
        df_feat['label'] = label
        return df_feat
        
    df_dinamis['clean_id'] = df_dinamis['extension_id'].apply(clean_id)
    
    # Aggregasi data dinamis
    dyn_agg = df_dinamis.groupby('clean_id').agg(
        dyn_total_reqs=('url', 'count'),
        dyn_unauth_reqs=('is_unauthorized_domain', lambda x: x.sum() if pd.api.types.is_numeric_dtype(x) else (x == True).sum()),
        dyn_post_reqs=('method', lambda x: (x.str.upper() == 'POST').sum()),
        dyn_unique_domains=('domain', 'nunique')
    ).reset_index()
    
    # Merge Statis dan Dinamis berdasarkan clean_id
    df_merged = pd.merge(df_statis, dyn_agg, on='clean_id', how='left')
    df_merged.fillna(0, inplace=True)
    df_merged['label'] = label
    
    return df_merged

if __name__ == "__main__":
    print("[*] Memulai Pembersihan dan Penggabungan Fitur 90 Ekstensi Baru...")
    
    # Path Data Statis
    statis_aman_csv = os.path.join(hasil_dir, "Statis", "statis_aman_41.csv")
    statis_rentan_csv = os.path.join(hasil_dir, "Statis", "statis_rentan_49.csv")
    
    # Path Data Dinamis
    dyn_aman_csv = os.path.join(base_dir, "Hasil_Analisis_Kandidat_Ekstensi", "dynamic_traffic_41_aman.csv")
    dyn_rentan_csv = os.path.join(hasil_dir, "Dinamis", "dynamic_traffic_49_rentan.csv")
    
    # Load Data
    df_stat_aman = pd.read_csv(statis_aman_csv) if os.path.exists(statis_aman_csv) else pd.DataFrame()
    df_stat_rentan = pd.read_csv(statis_rentan_csv) if os.path.exists(statis_rentan_csv) else pd.DataFrame()
    df_dyn_aman = pd.read_csv(dyn_aman_csv) if os.path.exists(dyn_aman_csv) else None
    df_dyn_rentan = pd.read_csv(dyn_rentan_csv) if os.path.exists(dyn_rentan_csv) else None
    
    # Proses Feature Extraction
    feat_aman = build_features(df_stat_aman, df_dyn_aman, label='Aman')
    feat_rentan = build_features(df_stat_rentan, df_dyn_rentan, label='Rentan')
    
    # Gabungkan menjadi 90 data baru
    df_90_baru = pd.concat([feat_aman, feat_rentan], ignore_index=True)
    
    # Hapus kolom extension_id lama yang berantakan, dan ganti nama clean_id menjadi extension_id
    df_90_baru.drop(columns=['extension_id'], inplace=True, errors='ignore')
    df_90_baru.rename(columns={'clean_id': 'extension_id'}, inplace=True)
    
    # Coba gabungkan dengan 110 dataset lama jika ditemukan
    dataset_final_path = os.path.join(hasil_dir, "Dataset_Final")
    os.makedirs(dataset_final_path, exist_ok=True)
    
    old_dataset_path = os.path.join(base_dir, "Thesis_Pipeline", "results", "dataset_v12_raw.csv")
    if os.path.exists(old_dataset_path):
        df_old = pd.read_csv(old_dataset_path)
        print(f"[*] Ditemukan dataset lama dengan {len(df_old)} baris. Menggabungkan...")
        
        # Gabungkan 110 + 90
        df_200 = pd.concat([df_old, df_90_baru], ignore_index=True)
        # Isi NaN dengan 0 untuk kolom-kolom kategori yang mungkin tidak ada di salah satunya
        df_200.fillna(0, inplace=True)
        
        out_file = os.path.join(dataset_final_path, "Dataset_200_Final_Bersih.csv")
        df_200.to_csv(out_file, index=False)
        print(f"[V] Berhasil membuat Dataset 200 Final! Tersimpan di: {out_file}")
    else:
        out_file = os.path.join(dataset_final_path, "Dataset_90_Baru_Bersih.csv")
        df_90_baru.to_csv(out_file, index=False)
        print(f"[V] Hanya membuat Dataset 90 Baru. Tersimpan di: {out_file}")
