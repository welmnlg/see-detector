import os
import sys
import pandas as pd
from tqdm import tqdm

# Set path absolut sesuai dengan metodologi Anda
base_dir = r"E:\Kuliah\Skripsi\Semhas\extension\see-detector"
sys.path.append(os.path.join(base_dir, "see_static_latest"))
from see_engine import analyze_extension

input_dir = os.path.join(base_dir, "data", "extracted", "kandidat_aman_baru_v13")
out_csv = os.path.join(base_dir, "Hasil_Analisis_Baru", "Statis_Aman_v13.csv")

# 9 Kategori sesuai Tabel 3.9 Skripsi Anda
all_cats = ['CE', 'CLE', 'FH', 'HE', 'HH', 'LF', 'UDown', 'UProf', 'UReq']
results = []

ext_dirs = [d for d in os.listdir(input_dir) if os.path.isdir(os.path.join(input_dir, d))]
print(f"[*] Memulai Analisis Statis untuk {len(ext_dirs)} Ekstensi Aman...")

for ext_id in tqdm(ext_dirs):
    ext_path = os.path.join(input_dir, ext_id)
    
    try:
        # Memanggil mesin statis asli (see_engine.py)
        res = analyze_extension(ext_path)
        if 'error' in res:
            print(f"Error {ext_id}: {res['error']}")
            continue
            
        features = res.get('features', {})
        cats = res.get('categories', [])
        
        # Ekstrak 3 fitur dasar statis
        row = {
            'extension_id': ext_id,
            'permissions_count': features.get('permissions_count', 0),
            'sensitive_perms_count': features.get('sensitive_perms_count', 0),
            'has_wildcard_cs': features.get('has_wildcard_cs', 0),
        }
        
        # Ekstrak 9 Fitur Kategori (One-Hot Encoding berdasarkan output mesin asli)
        for cat in all_cats:
            row[f'cat_{cat}'] = 1 if cat in cats else 0
            
        results.append(row)
    except Exception as e:
        print(f"Failed {ext_id}: {e}")

df = pd.DataFrame(results)
os.makedirs(os.path.dirname(out_csv), exist_ok=True)
df.to_csv(out_csv, index=False)
print(f"\n[V] Analisis Statis Selesai! Hasil tersimpan di:\n{out_csv}")
