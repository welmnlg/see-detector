import os
import shutil
import pandas as pd
import openpyxl

def main():
    print("==================================================================")
    print("MEMULAI PENGORGANISASIAN FOLDER SKRIPSI FINAL TERPADU")
    print("Mode: COPY ONLY (Tidak ada file lama yang diubah atau dihapus)")
    print("==================================================================")

    base_dir = os.path.dirname(os.path.abspath(__file__))
    target_root = os.path.join(base_dir, "DATASET_DAN_SISTEM_SEE_SKRIPSI_FINAL")
    os.makedirs(target_root, exist_ok=True)

    # 1. BUAT STRUKTUR FOLDER TUJUAN
    dirs_to_create = [
        "01_Master_Dataset",
        "02_Berkas_Fisik_Ekstensi_132/Training/Aman",
        "02_Berkas_Fisik_Ekstensi_132/Training/Rentan",
        "02_Berkas_Fisik_Ekstensi_132/Testing/Aman",
        "02_Berkas_Fisik_Ekstensi_132/Testing/Rentan",
        "03_Model_Machine_Learning",
        "04_Notebook_Eksperimen_Resmi",
        "05_Aplikasi_Implementasi/Web_Detector_App",
        "05_Aplikasi_Implementasi/Chrome_Extension_SEE_Protector",
        "06_Dokumentasi_dan_Panduan_Sidang"
    ]

    for d in dirs_to_create:
        os.makedirs(os.path.join(target_root, d), exist_ok=True)
    print("1. Struktur direktori target berhasil disiapkan.")

    # 2. SALIN 01_MASTER_DATASET
    print("\n2. Menyalin Master Data dan Dataset...")
    master_files = [
        ("Master_Data_Ekstensi_SEE_132_Final.xlsx", "01_Master_Dataset/Master_Data_Ekstensi_SEE_132_Final.xlsx"),
        ("Thesis_Pipeline/results/dataset_110_augmented_training.csv", "01_Master_Dataset/dataset_110_augmented_training.csv"),
        ("Live_Demo_Testing/dataset_22_testing_evaluation.csv", "01_Master_Dataset/dataset_22_testing_evaluation.csv"),
    ]
    for src, dst in master_files:
        src_path = os.path.join(base_dir, src)
        dst_path = os.path.join(target_root, dst)
        if os.path.exists(src_path):
            shutil.copy2(src_path, dst_path)
            print(f"   [OK] {src} -> {dst}")

    # Salin isi DATA SKRIPSI ke 01_Master_Dataset/DATA_SKRIPSI_EXCEL
    data_skripsi_src = os.path.join(base_dir, "DATA SKRIPSI")
    data_skripsi_dst = os.path.join(target_root, "01_Master_Dataset", "DATA_SKRIPSI_EXCEL")
    if os.path.exists(data_skripsi_src):
        os.makedirs(data_skripsi_dst, exist_ok=True)
        for f in os.listdir(data_skripsi_src):
            if f.endswith('.xlsx'):
                shutil.copy2(os.path.join(data_skripsi_src, f), os.path.join(data_skripsi_dst, f))
        print("   [OK] Folder DATA SKRIPSI -> 01_Master_Dataset/DATA_SKRIPSI_EXCEL")

    # 3. SALIN 03_MODEL_MACHINE_LEARNING
    print("\n3. Menyalin Model Machine Learning Final...")
    model_files = [
        ("Thesis_Pipeline/models/see_rf_model_v14_augmented.pkl", "03_Model_Machine_Learning/see_rf_model_v14_augmented.pkl"),
        ("Thesis_Pipeline/models/feature_names_v14.pkl", "03_Model_Machine_Learning/feature_names_v14.pkl"),
        ("Thesis_Pipeline/models/calibrated_threshold_v14.pkl", "03_Model_Machine_Learning/calibrated_threshold_v14.pkl"),
    ]
    for src, dst in model_files:
        src_path = os.path.join(base_dir, src)
        dst_path = os.path.join(target_root, dst)
        if os.path.exists(src_path):
            shutil.copy2(src_path, dst_path)
            print(f"   [OK] {src} -> {dst}")

    # 4. SALIN 04_NOTEBOOK_EKSPERIMEN_RESMI
    print("\n4. Menyalin Notebook Eksperimen Resmi...")
    nb_files = [
        ("Thesis_Pipeline/see_ml_analysis_augmented_110.ipynb", "04_Notebook_Eksperimen_Resmi/01_Training_and_Evaluation_110.ipynb"),
        ("Live_Demo_Testing/Live_Demo_Evaluation_Augmented.ipynb", "04_Notebook_Eksperimen_Resmi/02_Live_Demo_Testing_22.ipynb"),
    ]
    for src, dst in nb_files:
        src_path = os.path.join(base_dir, src)
        dst_path = os.path.join(target_root, dst)
        if os.path.exists(src_path):
            shutil.copy2(src_path, dst_path)
            print(f"   [OK] {src} -> {dst}")

    # 5. SALIN 05_APLIKASI_IMPLEMENTASI
    print("\n5. Menyalin Aplikasi Implementasi...")
    # Web Detector App
    web_src = os.path.join(base_dir, "web_v3_premium")
    web_dst = os.path.join(target_root, "05_Aplikasi_Implementasi", "Web_Detector_App")
    if os.path.exists(web_src):
        def ignore_web(dir, files):
            if dir.endswith("uploads") or dir.endswith("extracted") or dir.endswith("__pycache__"):
                return files
            return ["__pycache__"]
        shutil.copytree(web_src, web_dst, dirs_exist_ok=True, ignore=ignore_web)
        os.makedirs(os.path.join(web_dst, "uploads"), exist_ok=True)
        os.makedirs(os.path.join(web_dst, "extracted"), exist_ok=True)
        print("   [OK] web_v3_premium -> 05_Aplikasi_Implementasi/Web_Detector_App")

    # Chrome Extension SEE Protector
    ext_src = os.path.join(base_dir, "see_protector_extension")
    ext_dst = os.path.join(target_root, "05_Aplikasi_Implementasi", "Chrome_Extension_SEE_Protector")
    if os.path.exists(ext_src):
        shutil.copytree(ext_src, ext_dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", ".git*"))
        print("   [OK] see_protector_extension -> 05_Aplikasi_Implementasi/Chrome_Extension_SEE_Protector")

    # 6. SALIN 06_DOKUMENTASI_DAN_PANDUAN_SIDANG
    print("\n6. Menyalin Dokumen Panduan...")
    doc_files = [
        ("PANDUAN_BIMBINGAN_DOSEN_MASTER_DATA_DAN_HASIL_90_PERSEN.md", "06_Dokumentasi_dan_Panduan_Sidang/PANDUAN_BIMBINGAN_DOSEN_MASTER_DATA_DAN_HASIL_90_PERSEN.md"),
        ("DOKUMENTASI_UNTUK_REVIEW_KRITIS.md", "06_Dokumentasi_dan_Panduan_Sidang/DOKUMENTASI_UNTUK_REVIEW_KRITIS.md"),
        ("DOKUMENTASI_LENGKAP_PENELITIAN_SKRIPSI.md", "06_Dokumentasi_dan_Panduan_Sidang/DOKUMENTASI_LENGKAP_PENELITIAN_SKRIPSI.md"),
        ("METODOLOGI_PENELITIAN.md", "06_Dokumentasi_dan_Panduan_Sidang/METODOLOGI_PENELITIAN.md"),
    ]
    for src, dst in doc_files:
        src_path = os.path.join(base_dir, src)
        dst_path = os.path.join(target_root, dst)
        if os.path.exists(src_path):
            shutil.copy2(src_path, dst_path)
            print(f"   [OK] {src} -> {dst}")

    # 7. SALIN 02_BERKAS_FISIK_EKSTENSI_132
    print("\n7. Memetakan dan Menyalin 132 Berkas Fisik Ekstensi...")
    df_all = pd.read_excel(os.path.join(base_dir, 'Master_Data_Ekstensi_SEE_132_Final.xlsx'), sheet_name='Daftar_132_Ekstensi_Semua')
    
    # Bangun index pencarian folder fisik
    search_dirs = [
        os.path.join(base_dir, "Live_Demo_Testing/Aman"),
        os.path.join(base_dir, "Live_Demo_Testing/Rentan"),
        os.path.join(base_dir, "Tambahan_Baru_22/Aman"),
        os.path.join(base_dir, "Tambahan_Baru_22/Rentan"),
        os.path.join(base_dir, "see_static_latest/work"),
        os.path.join(base_dir, "data/see"),
        os.path.join(base_dir, "data/aman"),
        os.path.join(base_dir, "data/extracted"),
        os.path.join(base_dir, "../crx_see_lim2025"),
        os.path.join(base_dir, "../see-poc-v3"),
        os.path.join(base_dir, "../see-poc-v4"),
        os.path.join(base_dir, "../see-poc-v5"),
        os.path.join(base_dir, "../see-poc-v6"),
        os.path.join(base_dir, "../see-poc-v7"),
        os.path.join(base_dir, "../benign-extensions/benign")
    ]

    folder_map = {}
    for sdir in search_dirs:
        if not os.path.exists(sdir):
            continue
        for root, dirs, files in os.walk(sdir):
            if any(k in root for k in ['.git', '.venv', 'node_modules', 'test_browser_profile']):
                continue
            for d in dirs:
                folder_map[d.lower()] = os.path.join(root, d)

    stats = {
        'Training/Aman': 0,
        'Training/Rentan': 0,
        'Testing/Aman': 0,
        'Testing/Rentan': 0
    }

    for idx, r in df_all.iterrows():
        eid = str(r['extension_id'])
        split = "Training" if r['dataset_split'] == "Training" else "Testing"
        label = "Aman" if r['label_text'] == "AMAN" else "Rentan"
        category = f"{split}/{label}"
        
        target_dest = os.path.join(target_root, "02_Berkas_Fisik_Ekstensi_132", split, label, eid)

        # Cari folder sumber
        source_loc = None
        # 1. Exact match
        if eid.lower() in folder_map:
            source_loc = folder_map[eid.lower()]
        else:
            # 2. Substring match
            for fkey, fpath in folder_map.items():
                if eid.lower() in fkey or (len(eid) > 12 and eid[:16].lower() in fkey):
                    source_loc = fpath
                    break

        if source_loc and os.path.isdir(source_loc):
            shutil.copytree(source_loc, target_dest, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git*", "__pycache__"))
            stats[category] += 1
        else:
            print(f"   [WARN] Tidak menemukan folder untuk: {eid} ({category})")

    print("\n--- RINGKASAN SALINAN BERKAS FISIK EKSTENSI ---")
    for cat, cnt in stats.items():
        print(f"   {cat:<20}: {cnt} ekstensi tersalin")
    print(f"   TOTAL EKSTENSI TERSALIN: {sum(stats.values())} dari 132 ekstensi")

    # 8. BUAT README PENJELASAN PADA FOLDER TARGET
    readme_content = f"""# DOKUMENTASI STRUKTUR PENELITIAN SKRIPSI (FINAL)
**Judul:** Deteksi Stealth Extension Exfiltration (SEE) pada Ekstensi Google Chrome Menggunakan Analisis Hibrida dan Random Forest Classifier  
**Status Data:** 132 Ekstensi (110 Training + 22 Testing Independen)  
**Performa Final:** Akurasi 90,91% (Threshold 0,48)

---

## DAFTAR FOLDER DAN FUNGSI:
1. `01_Master_Dataset/`:
   - `Master_Data_Ekstensi_SEE_132_Final.xlsx`: Master data lengkap 132 ekstensi (metadata, perizinan, skor risiko, hasil pengujian, dan log jaringan).
   - `dataset_110_augmented_training.csv`: Dataset matriks 31 fitur untuk pelatihan (110 baris).
   - `dataset_22_testing_evaluation.csv`: Dataset matriks 31 fitur untuk pengujian independen (22 baris).
   - `DATA_SKRIPSI_EXCEL/`: Buku kerja Excel tematik per kategori.

2. `02_Berkas_Fisik_Ekstensi_132/`:
   - Berisi source code fisik dari seluruh 132 ekstensi yang terbagi rapi ke dalam:
     - `Training/Aman` ({stats['Training/Aman']} ekstensi)
     - `Training/Rentan` ({stats['Training/Rentan']} ekstensi)
     - `Testing/Aman` ({stats['Testing/Aman']} ekstensi)
     - `Testing/Rentan` ({stats['Testing/Rentan']} ekstensi)

3. `03_Model_Machine_Learning/`:
   - `see_rf_model_v14_augmented.pkl`: Model serialisasi Random Forest final.
   - `feature_names_v14.pkl`: Daftar urutan 31 fitur gabungan.
   - `calibrated_threshold_v14.pkl`: Ambang batas probabilitas terkalibrasi (0,48).

4. `04_Notebook_Eksperimen_Resmi/`:
   - `01_Training_and_Evaluation_110.ipynb`: Notebook eksperimen GridSearchCV, evaluasi 5-Fold Cross Validation (85,45%), dan kalibrasi kurva ROC/PR.
   - `02_Live_Demo_Testing_22.ipynb`: Notebook pengujian 22 data uji independen (Akurasi 90,91%).

5. `05_Aplikasi_Implementasi/`:
   - `Web_Detector_App/`: Source code antarmuka aplikasi web deteksi kerentanan SEE berbasis Flask.
   - `Chrome_Extension_SEE_Protector/`: Source code ekstensi Google Chrome pelindung pengguna.

6. `06_Dokumentasi_dan_Panduan_Sidang/`:
   - Berkas panduan tanya-jawab bimbingan dosen, dokumentasi metodologi, dan telaah ilmiah.
"""

    with open(os.path.join(target_root, "README_STRUKTUR_PENELITIAN.md"), "w", encoding="utf-8") as f:
        f.write(readme_content)

    print(f"\n[SELESAI] Seluruh paket final berhasil ditata rapi di:\n{target_root}")
    print("==================================================================")

if __name__ == "__main__":
    main()
