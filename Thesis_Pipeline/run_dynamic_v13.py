import os
import sys
import pandas as pd
import time

# Set path absolut sesuai metodologi
base_dir = r"E:\Kuliah\Skripsi\Semhas\extension\see-detector"
sys.path.append(os.path.join(base_dir, "dynamic", "see_traffic_capture"))

try:
    from see_traffic_runner import SEETrafficRunner
except ImportError:
    print("[!] Gagal mengimpor SEETrafficRunner. Pastikan file ada di dynamic/see_traffic_capture/see_traffic_runner.py")
    sys.exit(1)

input_dir = os.path.join(base_dir, "data", "extracted", "kandidat_aman_baru_v13")
out_csv = os.path.join(base_dir, "Hasil_Analisis_Baru", "Dinamis_Aman_v13_traffic.csv")
os.makedirs(os.path.dirname(out_csv), exist_ok=True)

ext_dirs = [d for d in os.listdir(input_dir) if os.path.isdir(os.path.join(input_dir, d))]
print(f"[*] Memulai Analisis Dinamis untuk {len(ext_dirs)} Ekstensi Aman...")

header_written = False

# Hapus file lama jika ada agar tidak menumpuk
if os.path.exists(out_csv):
    os.remove(out_csv)

for i, ext_id in enumerate(ext_dirs, 1):
    ext_path = os.path.join(input_dir, ext_id)
    print(f"\n==================================================")
    print(f"[{i}/{len(ext_dirs)}] Menganalisis Ekstensi: {ext_id}")
    print(f"==================================================")
    
    try:
        # Timeout dibatasi agar tidak berjam-jam (30 detik per skenario)
        runner = SEETrafficRunner(ext_path, timeout_per_scenario=30)
        res = runner.run_analysis()
        
        traffic = res.get('captured_traffic', [])
        print(f"  -> Selesai. Tertangkap {len(traffic)} baris traffic.")
        
        # Simpan ke CSV gabungan
        if traffic:
            df = pd.DataFrame(traffic)
            df.insert(0, 'extension_id', ext_id)  # Pastikan kolom ID ada di paling depan
            df.to_csv(out_csv, mode='a', index=False, header=not header_written)
            header_written = True
            
    except Exception as e:
        print(f"  [X] Gagal menjalankan dinamis pada {ext_id}: {e}")
        
    time.sleep(2) # Jeda sedikit agar Playwright dan memory browser rileks

print(f"\n[V] Analisis Dinamis Selesai! Seluruh traffic tersimpan di:\n{out_csv}")
