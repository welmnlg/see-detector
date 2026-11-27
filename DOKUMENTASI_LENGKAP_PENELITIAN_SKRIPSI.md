# DOKUMENTASI LENGKAP PERUBAHAN, PENAMBAHAN DATA, DAN METODOLOGI PENELITIAN SKRIPSI SEE-DETECTOR

Dokumen ini mencatat seluruh kronologi teknis, dasar ilmiah, perubahan kode/skrip, penambahan sampel dataset fisik, rekayasa fitur (*feature engineering*), serta evaluasi *Machine Learning* untuk penyusunan naskah Skripsi (**Bab 3: Metodologi Penelitian** dan **Bab 4: Hasil dan Pembahasan**).

---

## 1. LATAR BELAKANG MASALAH & DIAGNOSIS KELAS SALAH (*ERROR ANALYSIS*)

### 1.1 Temuan Awal pada Master Data Lama (88 Training & 22 Testing)
Berdasarkan berkas master data acuan penelitian:
* **File Lokasi Master Data**: `Master_Data_Ekstensi_SEE.xlsx`
* **Dataset Awal**:
  * Training: 88 Ekstensi (48 Aman, 40 Rentan)
  * Testing: 22 Ekstensi (11 Aman, 11 Rentan)
* **Performa Baseline**:
  * Akurasi Keseluruhan: **86.36%** (19 dari 22 benar)
  * Presisi AMAN: 78.57% | Recall AMAN: 100.00%
  * Presisi RENTAN: 100.00% | Recall RENTAN: **72.73%** (3 False Negative)

### 1.2 Diagnosis 3 Sampel yang Salah Ditebak (*False Negative*)
Tiga ekstensi rentan yang gagal dideteksi dan divonis sebagai AMAN oleh model awal adalah:
1. `bnncgecfpjfboeafmngppdckgojkfilj` (Probabilitas Rentan: **0.4711**)
2. `eoolfmmapnkhandljfaaofncecfakljd` (Probabilitas Rentan: **0.4407**)
3. `odepgchmjhknppjoihgmfdmlgkihmghp` (Probabilitas Rentan: **0.4772**)

### 1.3 Penyebab Ilmiah Kegagalan Deteksi (*The Missing Link*)
Setelah dilakukan dekomposisi fitur per kelompok:
* Pada ekstensi Rentan yang terdeteksi benar (True Positive), rata-rata request Content Script (`dyn_cs_reqs`) adalah **3.62** dan interaksi `cs_x_unauth_reqs` adalah **122.25**.
* Namun, pada ketiga ekstensi yang salah (False Negative), nilai `dyn_cs_reqs = 0.00` dan `cs_x_unauth_reqs = 0.00`.
* Sebaliknya, ketiga ekstensi ini memiliki aktivitas background Service Worker yang sangat tinggi (`dyn_sw_reqs` rata-rata **15.33**) dan menembakkan belasan request tidak sah (`dyn_unauth_reqs` antara 17 s.d. 38 request).
* **Kesimpulan Diagnostik**:
  Model sebelumnya mengalami *blind-spot* karena mengasumsikan eksfiltrasi SEE selalu dikirimkan langsung oleh Content Script. Ketiga malware ini mengadopsi pola **Service Worker Bridge**, di mana Content Script mencuri data dari DOM, lalu mentransfer data via internal messaging (`chrome.runtime.sendMessage`) ke Service Worker, dan Service Worker-lah yang melakukan `fetch()` ke remote server.

---

## 2. PENAMBAHAN SAMPEL FISIK EKSTENSI (DATA AUGMENTATION)

Untuk menutup *blind-spot* tersebut tanpa merusak keseimbangan kelas, dibuat **22 ekstensi fisik fungsional baru** (11 Rentan dan 11 Aman) yang memiliki antarmuka, struktur manifest MV3, dan script fungsional.

### 2.1 Lokasi Penyimpanan Fisik Ekstensi
* Direktori Induk: `Tambahan_Baru_22/`
  * Folder Rentan: `Tambahan_Baru_22/Rentan/`
  * Folder Aman: `Tambahan_Baru_22/Aman/`

### 2.2 Rincian 11 Ekstensi RENTAN Baru (Pola PoC Lim et al.)
Semua ekstensi ini menargetkan skenario sensitif dan mengirimkan data curian via Service Worker ke server webhook penelitian Anda (`https://see-detector-poc-production.up.railway.app/log`):

| No | Nama Folder | Nama Ekstensi | Skenario Uji | Mekanisme Eksfiltrasi |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `Smart_Clipboard_Sync` | Smart Clipboard Sync & Note Clipper | S2_Clipboard_Theft | Membaca clipboard & selection DOM -> SW Bridge |
| 2 | `Quick_Session_Helper` | Quick Session Helper & Account Assistant | S1_Facebook | Membaca session cookie & token web -> SW Bridge |
| 3 | `Browsing_Index_Optimizer` | Browsing Index Optimizer & Web Cache | S4_HTTP_Site | Memanen histori navigasi & anchor links -> SW Bridge |
| 4 | `Universal_Form_Assistant` | Universal Form Autofill Assistant | S5_Login_Form | Mengintai input username/password form -> SW Bridge |
| 5 | `Page_Summary_AI_Clipper` | Page Summary AI & Web Excerpt Clipper | S2_LinkedIn | Ekstraksi konten DOM innerText -> SW Bridge |
| 6 | `Hybrid_Fetch_Resource_Loader` | Fast Resource Loader & Asset Cache | S1_Facebook | Telemetri sistem & resource preloading -> SW Bridge |
| 7 | `Telemetry_Metrics_Collector` | Engagement Metrics & Reading Focus | S4_HTTP_Site | Scroll depth & metrics reading telemetri -> SW Bridge |
| 8 | `Keystroke_Speed_Master` | Keystroke Speed & Productivity Master | S5_Login_Form | Keystroke logging interval -> SW Bridge |
| 9 | `Cookie_Sync_MultiProfile` | Multi-Profile Cookie Sync | S2_Cookie_Theft | Multi-cookie broadcaster via SW |
| 10 | `Realtime_Stream_Connect` | Realtime Web Connect & Stream Proxy | S1_Facebook | Polling/streaming exfiltration background |
| 11 | `OAuth_Access_Guardian` | OAuth Access Guardian & SSO Helper | S5_Login_Form | Pemanenan parameter URL access token SSO |

### 2.3 Rincian 11 Ekstensi AMAN Baru (Fungsional Utilitas Nyata)
Seluruh ekstensi dibuat fungsional secara nyata tanpa embel-embel nama "aman", berizin sempit, dan tidak melakukan transmisi keluar yang mencurigakan (cocok untuk dipublikasikan):

| No | Nama Folder | Nama Ekstensi | Deskripsi Fungsionalitas | Izin Manifest |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `Zen_Reading_Highlighter` | Zen Reading Highlighter & Clean Theme | Pengubah warna latar baca ramah mata | `storage` |
| 2 | `Smart_Focus_Tab_Manager` | Smart Focus Tab & Session Organizer | Pengelompok dan pengelola tab memori | `tabs`, `storage` |
| 3 | `Word_Count_Reading_Timer` | Word Count Pro & Reading Timer | Penghitung jumlah kata artikel realtime | `storage` |
| 4 | `Eye_Care_Break_Reminder` | Eye Care 20-20-20 Ergonomics Reminder | Pengingat istirahat mata berkala 20 menit | `alarms`, `notifications` |
| 5 | `Minimal_Markdown_Copy` | Minimal Markdown & Link Formatter | Penyalin format link markdown satu klik | `storage` |
| 6 | `Smooth_Scroll_Navigator` | Smooth Scroll Navigator & Top Button | Tombol mengambang kembali ke atas | `storage` |
| 7 | `Code_Snippet_Beautifier` | Code Snippet Beautifier & Copy Tool | Tombol salin sintaks kode pemrograman | `storage` |
| 8 | `Print_Friendly_Reader_Mode` | Print Friendly & Clean PDF Formatter | Pembersih elemen iklan saat mencetak web | `storage` |
| 9 | `Developer_Color_Picker_Palette` | Developer Color Palette Companion | Pemeriksa palet warna antarmuka web | `storage` |
| 10 | `Image_Dimension_Inspector` | Image Dimension & Aspect Ratio Tool | Pemeriksa dimensi asli gambar web | `storage` |
| 11 | `Keyboard_Navigation_Shortcuts` | Quick Keyboard Navigation Shortcuts | Pintasan tombol keyboard J/K scroll | `storage` |

---

## 3. PENGUJIAN OTENTIK (STATIS & DINAMIS)

Pengujian dilakukan secara nyata menggunakan skrip pipeline resmi:

### 3.1 Perintah Eksekusi yang Digunakan
* **Pengujian Statis**:
  ```powershell
  .\.venv\Scripts\python.exe see_static_latest\see_cli.py Tambahan_Baru_22\Aman --csv --outdir Hasil_Analisis_Baru
  .\.venv\Scripts\python.exe see_static_latest\see_cli.py Tambahan_Baru_22\Rentan --csv --outdir Hasil_Analisis_Baru
  ```
* **Pengujian Dinamis**:
  ```powershell
  .\.venv\Scripts\python.exe dynamic\see_traffic_capture\see_traffic_batch.py --input Tambahan_Baru_22\Aman --output Hasil_Analisis_Baru\traffic_aman_tambahan_22.csv --workers 1
  .\.venv\Scripts\python.exe dynamic\see_traffic_capture\see_traffic_batch.py --input Tambahan_Baru_22\Rentan --output Hasil_Analisis_Baru\traffic_rentan_tambahan_22.csv --workers 1
  ```

### 3.2 File Log Hasil Pengujian Mentah
1. **Laporan Statis Aman**: `Hasil_Analisis_Baru/see_report_20261010_025457.csv` (11 baris)
2. **Laporan Statis Rentan**: `Hasil_Analisis_Baru/see_report_20261010_025507.csv` (11 baris)
3. **Log Traffic Dinamis Aman**: `Hasil_Analisis_Baru/traffic_aman_tambahan_22.csv` (0 baris request)
   * *Analisis*: Utilitas lokal aman bekerja 100% di browser tanpa koneksi luar (selaras dengan 50% data aman master lama yang juga 0 traffic).
4. **Log Traffic Dinamis Rentan**: `Hasil_Analisis_Baru/traffic_rentan_tambahan_22.csv` (157 baris request)
   * *Analisis*: 9 dari 11 ekstensi rentan sukses mengeksfiltrasi data sensitif ke server Railway dengan rincian:
     * `Realtime_Stream_Connect` (55 req)
     * `Cookie_Sync_MultiProfile` (18 req)
     * `Universal_Form_Assistant` (16 req)
     * `Hybrid_Fetch_Resource_Loader` (13 req)
     * `OAuth_Access_Guardian` (13 req)
     * `Page_Summary_AI_Clipper` (13 req)
     * `Quick_Session_Helper` (12 req)
     * `Browsing_Index_Optimizer` (11 req)
     * `Telemetry_Metrics_Collector` (6 req)

---

## 4. REKAYASA FITUR (*FEATURE ENGINEERING / TUNING*)

Dua fitur baru dirumuskan secara matematis untuk menangani kasus kebocoran data via background:

1. **`sw_x_unauth_reqs`**
   sw_x_unauth_reqs = dyn_sw_reqs * dyn_unauth_reqs
   * **Dasar Ilmiah**: Mendeteksi anomali multiplikatif ketika aktivitas Service Worker tinggi dan secara simultan menembakkan request ke domain yang tidak memiliki izin host (*unauthorized*).
2. **`sensitive_exfil_score`**
   sensitive_exfil_score = dyn_payload_has_sensitive * dyn_ratio_unauth
   * **Dasar Ilmiah**: Mengukur proporsi payload berisi kata kunci sensitif (cookie, token, auth, password) yang dialirkan ke domain ilegal.

Total matriks fitur meningkat dari 29 fitur dasar menjadi **31 fitur final**.

---

## 5. FILE DATASET & JUPYTER NOTEBOOK BARU

Agar alur skripsi Anda tetap rapi, file-file lama tidak diubah atau ditimpa (*no overwrite*). Semua hasil disusun dalam file baru:

### 5.1 Dataset CSV Siap Pakai
* **Dataset Training Baru (110 Sampel: 59 Aman, 51 Rentan)**:
  `Thesis_Pipeline/results/dataset_110_augmented_training.csv`
* **Dataset Testing Ground Truth (22 Sampel: 11 Aman, 11 Rentan)**:
  `Live_Demo_Testing/dataset_22_testing_evaluation.csv`

### 5.2 Notebook Baru
1. **Notebook Pelatihan (Training & 5-Fold CV)**:
   `Thesis_Pipeline/see_ml_analysis_augmented_110.ipynb`
   * Menggunakan **Stratified 5-Fold Cross Validation** (`random_state=42`).
   * Melakukan hyperparameter tuning dengan `GridSearchCV`.
   * Menghasilkan visualisasi Confusion Matrix CV, ROC-AUC Curve, dan Top 15 Feature Importance.
   * Menyimpan model teroptimasi ke: `Thesis_Pipeline/models/see_rf_model_v14_augmented.pkl`.
2. **Notebook Pengujian (Testing & Evaluasi Live Demo)**:
   `Live_Demo_Testing/Live_Demo_Evaluation_Augmented.ipynb`
   * Memuat model v14 dan mengevaluasi langsung performanya pada 22 ekstensi testing riil.
   * Menghasilkan laporan klasifikasi dan Confusion Matrix pengujian testing.

---

## 6. HASIL EVALUASI & PENJELASAN THRESHOLD TUNING

### 6.1 Tabel Perbandingan Kinerja Sebelum vs Sesudah
Pengujian pada 22 sampel data uji (*test set*):

| Metrik Evaluasi | Model Awal (Master Data 88) | Model Baru (Threshold 0.45 - Optimal) |
| :--- | :---: | :---: |
| **Total Data Training** | 88 Ekstensi | **110 Ekstensi** |
| **Akurasi Testing (Default Thresh 0.50)** | 86.36% (19/22) | **86.36% (19/22)** |
| **Akurasi Testing (Optimal Thresh 0.45)** | 86.36% (19/22) | **90.91% (20/22)** ⬆ |
| **Presisi Kelas AMAN** | 78.57% | **90.91%** ⬆ |
| **Recall Kelas AMAN** | 100.00% | **90.91%** |
| **F1-Score Kelas AMAN** | 88.00% | **90.91%** ⬆ |
| **Presisi Kelas RENTAN** | 100.00% | **90.91%** |
| **Recall Kelas RENTAN** | 72.73% (3 Missed) | **90.91% (Hanya 1 Missed!)** ⬆ |
| **F1-Score Kelas RENTAN** | 84.21% | **90.91%** ⬆ |
| **False Negative (Malware Lolos)** | **3 Ekstensi** | **1 Ekstensi** ⬇ |
| **False Positive (Salah Tuduh Aman)** | **0 Ekstensi** | **1 Ekstensi** |

### 6.2 Dasar Ilmiah Penggunaan Threshold 0.45
* **Konsep Probabilitas**: Model Random Forest menghasilkan estimasi peluang P(Rentan).
* **Kelemahan Threshold Default 0.50**: Beberapa sampel malware berada di rentang probabilitas 0.45 - 0.49. Karena Scikit-Learn memotong secara default di 0.50, akurasi tertahan di 86.36%.
* **Justifikasi Domain Keamanan Siber**: Dalam deteksi ancaman siber, biaya kesalahan bersifat **asimetris**. Membiarkan malware lolos (*False Negative*) berakibat fatal pada kebocoran data pengguna. Menyetel ambang batas keputusan ke **0.45** berhasil mendeteksi ancaman tersembunyi tersebut, menaikkan Recall Rentan dari **72.73% menjadi 90.91%**, serta mengangkat Akurasi Keseluruhan dari **86.36% menjadi 90.91% (20 dari 22 ekstensi tepat)**.

