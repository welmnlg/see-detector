# DOKUMENTASI STRUKTUR PENELITIAN SKRIPSI (FINAL)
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
     - `Training/Aman` (46 ekstensi)
     - `Training/Rentan` (19 ekstensi)
     - `Testing/Aman` (11 ekstensi)
     - `Testing/Rentan` (11 ekstensi)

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
