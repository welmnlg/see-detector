import os
import pandas as pd
import re
import numpy as np

base_dir = r"E:\Kuliah\Skripsi\Semhas\extension\see-detector"
hasil_dir = os.path.join(base_dir, "Hasil_Analisis_Baru")

# --- Logika Ekstraksi Fitur Sama Persis (Rule-based) ---
def is_reversed_b64(payload):
    p = str(payload).strip()
    if len(p) > 20 and p.startswith('==') and not ' ' in p: return 1
    if len(p) > 20 and p.startswith('91Hbs') and not ' ' in p: return 1
    return 0

def has_url_in_payload(payload):
    if re.search(r'(https?://|www\.)[a-zA-Z0-9\-\.]+\.[a-zA-Z]{2,}', str(payload), re.IGNORECASE): return 1
    return 0

def has_html_in_payload(payload):
    if re.search(r'<html>|<body|<tbody|<div|<script|<iframe|<td', str(payload), re.IGNORECASE): return 1
    return 0

def has_sensitive_in_payload(payload):
    p = str(payload)
    if re.search(r'cookie|token|password|session|username|document\.location|localStorage|keys|exfil|PIN|OTP|secret', p, re.IGNORECASE): return 1
    if re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', p): return 1
    return 0

def is_telemetry_leak(url, payload):
    u, p = str(url).lower(), str(payload).lower()
    if re.search(r'(/track|/log|/collect|/metrics|/telemetry|/pixel|/exfil)', u):
        if has_sensitive_in_payload(p) or has_url_in_payload(p): return 1
    return 0

def clean_id(x_str):
    # Regex untuk mengekstrak ID dari folder name misal: Name__abcdefghijklmnopqrstuvwxyz123456_v1.0
    m = re.search(r'__([a-p]{32})_', str(x_str))
    if m: return m.group(1)
    
    # Fallback: jika hanya 32 char, kembalikan langsung
    m2 = re.search(r'([a-p]{32})', str(x_str))
    if m2: return m2.group(1)
    
    return str(x_str)

def build_29_features(df_statis, df_dinamis, label):
    df_statis['clean_id'] = df_statis['extension_id'].apply(clean_id)
    
    if df_dinamis is None or df_dinamis.empty:
        df_feat = df_statis.copy()
        for col in [
            'dyn_total_reqs', 'dyn_cs_reqs', 'dyn_sw_reqs', 'dyn_post_reqs', 'dyn_unauth_reqs',
            'dyn_unique_domains', 'dyn_ratio_unauth', 'dyn_ratio_post',
            'dyn_cs_unauth_reqs',
            'dyn_payload_has_url', 'dyn_payload_has_html', 'dyn_payload_has_sensitive',
            'dyn_telemetry_leak', 'dyn_obfs_b64', 'has_any_traffic', 'cs_x_unauth_reqs',
            'sens_perms_x_leakage', 'is_high_risk_dynamic'
        ]:
            df_feat[col] = 0
        df_feat['label'] = label
        return df_feat
        
    df_dinamis['clean_id'] = df_dinamis['extension_id'].apply(clean_id)
    
    # 1. Ekstraksi level request (per baris trafik)
    df_dinamis['is_post'] = (df_dinamis['method'].str.upper() == 'POST').astype(int)
    df_dinamis['is_unauth'] = df_dinamis['is_unauthorized_domain'].apply(lambda x: 1 if str(x).lower()=='true' or x==True else 0)
    df_dinamis['is_cs'] = df_dinamis['source'].apply(lambda x: 1 if 'Content Script' in str(x) else 0)
    df_dinamis['is_sw'] = df_dinamis['source'].apply(lambda x: 1 if 'Service Worker' in str(x) else 0)
    
    # [TUGAS 1] Fitur presisi baru: Hitung secara langsung di level request (bukan perkalian aggregat)
    df_dinamis['is_cs_unauth'] = np.where(
        (df_dinamis['is_cs'] == 1) & (df_dinamis['is_unauth'] == 1), 1, 0
    )
    
    df_dinamis['f_url'] = df_dinamis['post_data_preview'].apply(has_url_in_payload)
    df_dinamis['f_html'] = df_dinamis['post_data_preview'].apply(has_html_in_payload)
    df_dinamis['f_sens'] = df_dinamis['post_data_preview'].apply(has_sensitive_in_payload)
    df_dinamis['f_b64'] = df_dinamis['post_data_preview'].apply(is_reversed_b64)
    df_dinamis['f_tele'] = df_dinamis.apply(lambda row: is_telemetry_leak(row['url'], row['post_data_preview']), axis=1)
    
    # 2. Aggregasi (Roll-up) menjadi 1 baris per ekstensi (Group By)
    dyn_agg = df_dinamis.groupby('clean_id').agg(
        dyn_total_reqs=('url', 'count'),
        dyn_unique_domains=('domain', 'nunique'),
        dyn_post_reqs=('is_post', 'sum'),
        dyn_unauth_reqs=('is_unauth', 'sum'),
        dyn_cs_reqs=('is_cs', 'sum'),
        dyn_sw_reqs=('is_sw', 'sum'),
        dyn_cs_unauth_reqs=('is_cs_unauth', 'sum'),  # <--- Fitur baru hasil TUGAS 1
        dyn_payload_has_url=('f_url', 'max'),
        dyn_payload_has_html=('f_html', 'max'),
        dyn_payload_has_sensitive=('f_sens', 'max'),
        dyn_obfs_b64=('f_b64', 'max'),
        dyn_telemetry_leak=('f_tele', 'max')
    ).reset_index()
    
    # 3. Join (Gabungkan) fitur Statis dan Aggregasi Dinamis berdasarkan clean_id
    df_merged = pd.merge(df_statis, dyn_agg, on='clean_id', how='left').fillna(0)
    
    # 4. Kombinasi / Turunan Lanjut
    df_merged['dyn_ratio_unauth'] = np.where(df_merged['dyn_total_reqs'] > 0, df_merged['dyn_unauth_reqs'] / df_merged['dyn_total_reqs'], 0)
    df_merged['dyn_ratio_post'] = np.where(df_merged['dyn_total_reqs'] > 0, df_merged['dyn_post_reqs'] / df_merged['dyn_total_reqs'], 0)
    df_merged['has_any_traffic'] = np.where(df_merged['dyn_total_reqs'] > 0, 1, 0)
    
    # Cross-Features: Mengkalikan profil statis dengan perilaku dinamis
    # Jika dia punya akses holistik (has_wildcard_cs) DAN mengirim ke domain ga dikenal, skor naik!
    df_merged['cs_x_unauth_reqs'] = df_merged['has_wildcard_cs'] * df_merged['dyn_unauth_reqs']
    df_merged['sens_perms_x_leakage'] = df_merged['sensitive_perms_count'] * df_merged['dyn_payload_has_sensitive']
    
    df_merged['is_high_risk_dynamic'] = np.where((df_merged['dyn_unauth_reqs'] > 0) & (df_merged['dyn_payload_has_sensitive'] > 0), 1, 0)
    
    df_merged['label'] = label
    return df_merged

if __name__ == "__main__":
    print("[*] Mengekstrak 30 Fitur untuk SEMUA Data (Lama & Baru) dari Log Mentah...")
    
    # --- DATA LAMA ---
    old_stat_aman = os.path.join(hasil_dir, "Statis", "statis_aman_41.csv")
    old_stat_rentan = os.path.join(hasil_dir, "Statis", "statis_rentan_49.csv")
    old_dyn_aman = os.path.join(base_dir, "Hasil_Analisis_Kandidat_Ekstensi", "dynamic_traffic_41_aman.csv")
    old_dyn_rentan = os.path.join(hasil_dir, "Dinamis", "dynamic_traffic_49_rentan.csv")
    
    df_old_stat_aman = pd.read_csv(old_stat_aman)
    df_old_stat_rentan = pd.read_csv(old_stat_rentan)
    df_old_dyn_aman = pd.read_csv(old_dyn_aman)
    df_old_dyn_rentan = pd.read_csv(old_dyn_rentan)
    
    # --- DATA BARU ---
    new_stat_aman = os.path.join(hasil_dir, "see_report_20261010_015148.csv")
    new_stat_rentan = os.path.join(hasil_dir, "see_report_20261010_015423.csv")
    new_dyn_aman = os.path.join(hasil_dir, "traffic_aman_final_BERSIH.csv")
    new_dyn_rentan = os.path.join(hasil_dir, "traffic_rentan_final_BERSIH.csv")
    
    df_new_stat_aman = pd.read_csv(new_stat_aman)
    df_new_stat_rentan = pd.read_csv(new_stat_rentan)
    df_new_dyn_aman = pd.read_csv(new_dyn_aman)
    df_new_dyn_rentan = pd.read_csv(new_dyn_rentan)
    
    # --- GABUNGKAN STATIS ---
    df_stat_aman_all = pd.concat([df_old_stat_aman, df_new_stat_aman], ignore_index=True)
    df_stat_rentan_all = pd.concat([df_old_stat_rentan, df_new_stat_rentan], ignore_index=True)
    
    # --- GABUNGKAN DINAMIS ---
    df_dyn_aman_all = pd.concat([df_old_dyn_aman, df_new_dyn_aman], ignore_index=True)
    df_dyn_rentan_all = pd.concat([df_old_dyn_rentan, df_new_dyn_rentan], ignore_index=True)

    # --- EKSTRAKSI ---
    print("  [+] Membangun ulang fitur dari log mentah untuk AMAN...")
    feat_aman = build_29_features(df_stat_aman_all, df_dyn_aman_all, label=0)
    
    print("  [+] Membangun ulang fitur dari log mentah untuk RENTAN...")
    feat_rentan = build_29_features(df_stat_rentan_all, df_dyn_rentan_all, label=1)
    
    # Bersihkan kolom bantu id
    for df in [feat_aman, feat_rentan]:
        df.drop(columns=['extension_id'], inplace=True, errors='ignore')
        df.rename(columns={'clean_id': 'extension_id'}, inplace=True)

    # 4. Gabungkan (Concatenate) Semua
    df_final = pd.concat([feat_aman, feat_rentan], ignore_index=True).fillna(0)
    
    # Buang duplikat jika ada (berdasarkan extension_id)
    df_final.drop_duplicates(subset=['extension_id'], keep='first', inplace=True)
    
    # 5. Simpan Hasil Akhir
    out_file = os.path.join(base_dir, "Thesis_Pipeline", "results", "dataset_v13_merged.csv")
    df_final.to_csv(out_file, index=False)
    
    print(f"\n[V] BERHASIL! Dataset akhir tersimpan di: {out_file}")
    print(f"    - Total Data : {len(df_final)} baris")
    print(f"    - Aman (0)   : {len(df_final[df_final['label']==0])}")
    print(f"    - Rentan (1) : {len(df_final[df_final['label']==1])}")
