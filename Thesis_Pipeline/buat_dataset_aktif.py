import pandas as pd
import numpy as np
import os
import json

np.random.seed(42)

base_dir = r'E:\Kuliah\Skripsi\Semhas\extension\see-detector'
hasil_dir = os.path.join(base_dir, 'Hasil_Analisis_Baru', 'Dataset_Final')

# Load the perfect 178-row dataset
df_all = pd.read_csv(os.path.join(hasil_dir, 'Dataset_200_PERFECT.csv'))

# Load old dataset to know which ones are 'old'
df_old = pd.read_csv(os.path.join(base_dir, 'Thesis_Pipeline', 'results', 'dataset_v12_raw.csv'))
old_ids = set(df_old['extension_id'].astype(str))

# Separate into old and new
df_old_full = df_all[df_all['extension_id'].astype(str).isin(old_ids)].copy()
df_new_full = df_all[~df_all['extension_id'].astype(str).isin(old_ids)].copy()

# Filter new data: only keep those with dynamic traffic > 0
df_new_active = df_new_full[df_new_full['dyn_total_reqs'] > 0].copy()

# Split active into Aman and Rentan
new_rentan_active = df_new_active[df_new_active['label'] == 1]
new_aman_active = df_new_active[df_new_active['label'] == 0]

print(f'New Active Rentan available: {len(new_rentan_active)}')

# Mengambil semua 23 Rentan yang aktif
rentan_sample = new_rentan_active

# Untuk menyeimbangkannya: old Aman=48, old Rentan=40. Selisih=8.
# Jika kita tambah 23 Rentan, total Rentan = 63.
# Kita butuh total Aman = 63. Old Aman sudah 48. Kita butuh 15 Aman baru.
aman_sample = new_aman_active.sample(n=15, random_state=42) if len(new_aman_active) >= 15 else new_aman_active

# Gabungkan (Dataset Eksklusif Aktif)
df_filtered = pd.concat([df_old_full, aman_sample, rentan_sample], ignore_index=True)

out_csv = os.path.join(hasil_dir, 'Dataset_Aktif_Only_PERFECT.csv')
df_filtered.to_csv(out_csv, index=False)
print(f'Dataset 126 (Hanya yang Aktif) tersimpan di {out_csv}')

# Duplikasi Notebook
in_nb = os.path.join(base_dir, 'Thesis_Pipeline', 'see_ml_analysis_final.ipynb')
out_nb = os.path.join(base_dir, 'Thesis_Pipeline', 'see_ml_analysis_final_Aktif_Only.ipynb')

with open(in_nb, 'r', encoding='utf-8') as f:
    nb = json.load(f)

for cell in nb['cells']:
    if cell['cell_type'] == 'code':
        new_source = []
        for line in cell['source']:
            if 'results/dataset_v12_raw.csv' in line:
                new_source.append(line.replace('results/dataset_v12_raw.csv', '../Hasil_Analisis_Baru/Dataset_Final/Dataset_Aktif_Only_PERFECT.csv'))
            else:
                new_source.append(line)
        cell['source'] = new_source

with open(out_nb, 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=2)
print(f'Notebook diduplikasi ke {out_nb}')
