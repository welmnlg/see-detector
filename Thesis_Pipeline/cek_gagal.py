import pandas as pd
import os

base = r'E:\Kuliah\Skripsi\Semhas\extension\see-detector'
csv_dyn = os.path.join(base, r'Hasil_Analisis_Baru\Dinamis\dynamic_traffic_49_rentan.csv')
csv_dist = os.path.join(base, r'Hasil_Analisis_Kandidat_Ekstensi\Distribusi_Serangan_PoC.csv')

df_dyn = pd.read_csv(csv_dyn)
df_dist = pd.read_csv(csv_dist)

print(f'Total baris traffic: {len(df_dyn)}')
df_exfil = df_dyn[df_dyn['url'].str.contains('loca.lt', na=False, case=False)]
success_ids = set(df_exfil['extension_id'].unique())
print(f'Total ekstensi sukses eksfiltrasi: {len(success_ids)}')

df_dist['Success'] = df_dist['extension_id'].apply(lambda x: x in success_ids)

print('\n=== Distribusi Sukses vs Gagal per Kategori ===')
summary = df_dist.groupby('kategori_see_diinjeksi')['Success'].agg(['count', 'sum'])
summary.columns = ['Total Injected', 'Success Triggered']
summary['Failed'] = summary['Total Injected'] - summary['Success Triggered']
print(summary)

print('\n=== Contoh 5 Ekstensi Gagal ===')
failed_df = df_dist[~df_dist['Success']].head(5)
for _, row in failed_df.iterrows():
    print(f"- {row['extension_id']} | Kategori: {row['kategori_see_diinjeksi']}")
