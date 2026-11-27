import os
import pandas as pd
import re
import numpy as np

base_dir = r"E:\Kuliah\Skripsi\Semhas\extension\see-detector"
hasil_dir = os.path.join(base_dir, "Hasil_Analisis_Baru")

# --- Logika Regex sama persis dengan Notebook Anda ---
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
    if re.search(r'(/track|/log|/collect|/metrics|/telemetry|/pixel)', u):
        if has_sensitive_in_payload(p) or has_url_in_payload(p): return 1
    return 0

def clean_id(x_str):
    m = re.search(r'__([a-p]{32})_', str(x_str))
    return m.group(1) if m else str(x_str)

def build_29_features(df_statis, df_dinamis, label):
    df_statis['clean_id'] = df_statis['extension_id'].apply(clean_id)
    
    # Jika tidak ada traffic, siapkan dataframe berisi 0
    if df_dinamis is None or df_dinamis.empty:
        df_feat = df_statis.copy()
        for col in [
            'dyn_total_reqs', 'dyn_cs_reqs', 'dyn_sw_reqs', 'dyn_post_reqs', 'dyn_unauth_reqs',
            'dyn_unique_domains', 'dyn_ratio_unauth', 'dyn_ratio_post',
            'dyn_payload_has_url', 'dyn_payload_has_html', 'dyn_payload_has_sensitive',
            'dyn_telemetry_leak', 'dyn_obfs_b64', 'has_any_traffic', 'cs_x_unauth_reqs',
            'sens_perms_x_leakage', 'is_high_risk_dynamic'
        ]:
            df_feat[col] = 0
        df_feat['label'] = label
        return df_feat
        
    df_dinamis['clean_id'] = df_dinamis['extension_id'].apply(clean_id)
    
    # Pre-compute baris per baris
    df_dinamis['is_post'] = (df_dinamis['method'].str.upper() == 'POST').astype(int)
    df_dinamis['is_unauth'] = df_dinamis['is_unauthorized_domain'].apply(lambda x: 1 if str(x).lower()=='true' or x==True else 0)
    df_dinamis['is_cs'] = df_dinamis['source'].apply(lambda x: 1 if 'Content Script' in str(x) else 0)
    df_dinamis['is_sw'] = df_dinamis['source'].apply(lambda x: 1 if 'Service Worker' in str(x) else 0)
    
    df_dinamis['f_url'] = df_dinamis['post_data_preview'].apply(has_url_in_payload)
    df_dinamis['f_html'] = df_dinamis['post_data_preview'].apply(has_html_in_payload)
    df_dinamis['f_sens'] = df_dinamis['post_data_preview'].apply(has_sensitive_in_payload)
    df_dinamis['f_b64'] = df_dinamis['post_data_preview'].apply(is_reversed_b64)
    df_dinamis['f_tele'] = df_dinamis.apply(lambda row: is_telemetry_leak(row['url'], row['post_data_preview']), axis=1)
    
    # Aggregasi
    dyn_agg = df_dinamis.groupby('clean_id').agg(
        dyn_total_reqs=('url', 'count'),
        dyn_unique_domains=('domain', 'nunique'),
        dyn_post_reqs=('is_post', 'sum'),
        dyn_unauth_reqs=('is_unauth', 'sum'),
        dyn_cs_reqs=('is_cs', 'sum'),
        dyn_sw_reqs=('is_sw', 'sum'),
        dyn_payload_has_url=('f_url', 'max'),
        dyn_payload_has_html=('f_html', 'max'),
        dyn_payload_has_sensitive=('f_sens', 'max'),
        dyn_obfs_b64=('f_b64', 'max'),
        dyn_telemetry_leak=('f_tele', 'max')
    ).reset_index()
    
    # Merge
    df_merged = pd.merge(df_statis, dyn_agg, on='clean_id', how='left').fillna(0)
    
    # Hitung fitur turunan
    df_merged['dyn_ratio_unauth'] = np.where(df_merged['dyn_total_reqs'] > 0, df_merged['dyn_unauth_reqs'] / df_merged['dyn_total_reqs'], 0)
    df_merged['dyn_ratio_post'] = np.where(df_merged['dyn_total_reqs'] > 0, df_merged['dyn_post_reqs'] / df_merged['dyn_total_reqs'], 0)
    df_merged['has_any_traffic'] = np.where(df_merged['dyn_total_reqs'] > 0, 1, 0)
    df_merged['cs_x_unauth_reqs'] = df_merged['has_wildcard_cs'] * df_merged['dyn_unauth_reqs']
    df_merged['sens_perms_x_leakage'] = df_merged['sensitive_perms_count'] * df_merged['dyn_payload_has_sensitive']
    
    # Is_high_risk (Heuristic: punya banyak auth/sens dan unauth req)
    df_merged['is_high_risk_dynamic'] = np.where((df_merged['dyn_unauth_reqs'] > 0) & (df_merged['dyn_payload_has_sensitive'] > 0), 1, 0)
    
    df_merged['label'] = label
    return df_merged

if __name__ == "__main__":
    print("[*] Mengekstrak 29 Fitur untuk Ekstensi Baru...")
    
    df_old = pd.read_csv(os.path.join(base_dir, "Thesis_Pipeline", "results", "dataset_v12_raw.csv"))
    
    df_stat_aman = pd.read_csv(os.path.join(hasil_dir, "Statis", "statis_aman_41.csv"))
    df_stat_rentan = pd.read_csv(os.path.join(hasil_dir, "Statis", "statis_rentan_49.csv"))
    
    df_dyn_aman = pd.read_csv(os.path.join(base_dir, "Hasil_Analisis_Kandidat_Ekstensi", "dynamic_traffic_41_aman.csv"))
    df_dyn_rentan = pd.read_csv(os.path.join(hasil_dir, "Dinamis", "dynamic_traffic_49_rentan.csv"))

    feat_aman = build_29_features(df_stat_aman, df_dyn_aman, 0)
    feat_rentan = build_29_features(df_stat_rentan, df_dyn_rentan, 1)
    
    feat_aman.drop(columns=['extension_id'], inplace=True, errors='ignore')
    feat_aman.rename(columns={'clean_id': 'extension_id'}, inplace=True)
    feat_rentan.drop(columns=['extension_id'], inplace=True, errors='ignore')
    feat_rentan.rename(columns={'clean_id': 'extension_id'}, inplace=True)

    df_200 = pd.concat([df_old, feat_aman, feat_rentan], ignore_index=True).fillna(0)
    
    out_dir = os.path.join(hasil_dir, "Dataset_Final")
    out_200 = os.path.join(out_dir, "Dataset_200_PERFECT.csv")
    df_200.to_csv(out_200, index=False)
    print(f"[V] Berhasil! Tersimpan di: {out_200} dengan {len(df_200.columns)} fitur!")
