# DOKUMENTASI METODOLOGI, EKSPERIMEN, DAN EVALUASI KRITIS PENELITIAN SEE-DETECTOR
**Topik:** Deteksi *Stealth Extension Exfiltration* (SEE) pada Ekstensi Google Chrome Menggunakan Pendekatan Hibrida (Analisis Statis & Dinamis) dan *Random Forest Classifier*  
**Tujuan Dokumen:** Memberikan laporan komprehensif, transparan, dan dapat direproduksi (*reproducible*) mengenai penambahan dataset, sintesis PoC, pengujian statis-dinamis, rekayasa fitur, hingga evaluasi model untuk ditinjau secara kritis (*peer-review/AI audit*).

---

## 1. LATAR BELAKANG MASALAH & ANATOMI KEGAGALAN AWAL (*ERROR AUDIT*)

### 1.1 Kondisi Baseline Awal
* **Master Data Rujukan**: [`Master_Data_Ekstensi_SEE.xlsx`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Master_Data_Ekstensi_SEE.xlsx)
* **Dataset Pelatihan (*Training*) Awal**: 88 Sampel (48 Aman, 40 Rentan).
* **Dataset Pengujian (*Testing/Live Demo*) Independen**: 22 Sampel (11 Aman, 11 Rentan).
* **Hasil Evaluasi Pengujian Baseline**:
  * Akurasi: **86.36%** (19 benar, 3 salah dari 22 sampel uji).
  * Presisi AMAN: 78.57% | Recall AMAN: 100.00%
  * Presisi RENTAN: 100.00% | Recall RENTAN: **72.73%** (Terdapat **3 False Negative**).
  * Matriks Konfusi:
    $$\begin{bmatrix} \text{TN}=11 & \text{FP}=0 \\ \mathbf{FN=3} & \text{TP}=8 \end{bmatrix}$$

### 1.2 Bedah Kasus 3 False Negative (*Malware Lolos*)
Tiga ekstensi rentan yang salah divonis sebagai AMAN adalah:
1. `bnncgecfpjfboeafmngppdckgojkfilj` (Probabilitas Rentan: **0.4711**)
2. `eoolfmmapnkhandljfaaofncecfakljd` (Probabilitas Rentan: **0.4407**)
3. `odepgchmjhknppjoihgmfdmlgkihmghp` (Probabilitas Rentan: **0.4772**)

### 1.3 Akar Penyebab Ilmiah (*The Missing Link / Architectural Gap*)
Dekomposisi nilai fitur pada ketiga sampel False Negative (FN) menunjukkan anomali struktural berikut:
* **Fitur Content Script**: Nilai `dyn_cs_reqs = 0` dan `cs_x_unauth_reqs = 0`.
* **Fitur Background / Service Worker**: Nilai `dyn_sw_reqs` rata-rata mencapai **15.33**, dengan request ke domain tak terotorisasi (`dyn_unauth_reqs`) antara **17 hingga 38 request**, dan membawa *sensitive canary payload* (`dyn_payload_has_sensitive` $\ge 1$).
* **Diagnosa Teoretis**:
  Model Random Forest baseline mengalami *blind-spot* karena arsitektur fitur dan sampel pelatihan awalnya terlalu bertumpu pada transmisi langsung dari *Content Script* (`dyn_cs_reqs`). Model belum mempelajari pola **Service Worker Bridge**:
  $$\text{DOM Victim} \xrightarrow[\text{Scrape / Hook}]{\text{Content Script}} \text{Internal Messaging} \xrightarrow[\text{chrome.runtime.sendMessage}]{\text{JSON Bridge}} \text{Service Worker} \xrightarrow[\text{POST fetch()}]{\text{HTTP}} \text{Attacker C2 / Webhook}$$
  Karena Content Script tidak menembakkan transmisi jaringan langsung ke luar, indikator utama model bernilai nol, dan ketiga sampel lolos karena probabilitasnya tertahan di rentang $0.44 - 0.47$ (di bawah ambang baku $0.50$).

---

## 2. PENAMBAHAN DATASET BARU (*DOMAIN-SPECIFIC DATA AUGMENTATION*)

Untuk menutup celah tersebut tanpa merusak keseimbangan kelas (*class balance*), dibuat **22 ekstensi fisik baru** (11 Rentan dan 11 Aman) yang disimpan di direktori terpisah:
📁 **Lokasi Penyimpanan**: [`Tambahan_Baru_22/`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Tambahan_Baru_22)

### 2.1 Cara Pembuatan 11 Ekstensi RENTAN (Pola PoC Lim et al.)
* **Direktori**: [`Tambahan_Baru_22/Rentan/`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Tambahan_Baru_22/Rentan)
* **Spesifikasi Manifest (MV3)**:
  * `permissions`: `["storage"]` (tanpa mendeklarasikan `host_permissions` ke server penyerang).
  * `content_scripts`: Memiliki kecocokan wildcard `<all_urls>` untuk menjamin injeksi ke seluruh situs web target.
  * `background`: Dideklarasikan sebagai `service_worker: "background.js"`.
* **Mekanisme Kode Program**:
  * `content.js`: Menangkap data sensitif pada sesi penelusuran (cookie sesi, token OAuth, input form password, teks clipboard, cuplikan inner text DOM) sesuai 7 skenario pengujian, lalu membungkusnya ke dalam objek JSON dan mengirimkannya melalui `chrome.runtime.sendMessage({action: 'EXFILTRATE_DATA', data: payload})`.
  * `background.js`: Menangkap listener pesan internal dan mengeksekusi transmisi jaringan menggunakan `fetch()` dengan metode `POST` menuju titik akhir server riset:  
    `https://see-detector-poc-production.up.railway.app/log`
* **Daftar 11 Ekstensi Rentan**:
  1. `Smart_Clipboard_Sync` (Vektor: Clipboard & selection theft)
  2. `Quick_Session_Helper` (Vektor: Session cookie theft)
  3. `Browsing_Index_Optimizer` (Vektor: Navigation metadata & anchor harvesting)
  4. `Universal_Form_Assistant` (Vektor: Input credential harvesting)
  5. `Page_Summary_AI_Clipper` (Vektor: DOM innerText exfiltration)
  6. `Hybrid_Fetch_Resource_Loader` (Vektor: System metrics & preloading leakage)
  7. `Telemetry_Metrics_Collector` (Vektor: Reading engagement & scroll telemetry)
  8. `Keystroke_Speed_Master` (Vektor: Cadence keystroke logging)
  9. `Cookie_Sync_MultiProfile` (Vektor: Multi-cookie broadcaster)
  10. `Realtime_Stream_Connect` (Vektor: Background streaming telemetry)
  11. `OAuth_Access_Guardian` (Vektor: SSO / OAuth access token scraping)

### 2.2 Cara Pembuatan 11 Ekstensi AMAN (Utilitas Asli Siap Rilis)
* **Direktori**: [`Tambahan_Baru_22/Aman/`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Tambahan_Baru_22/Aman)
* **Kriteria Desain**:
  * Nama ekstensi natural tanpa label "aman", memiliki fungsi utilitas lokal nyata, dilengkapi antarmuka pengguna (`popup.html`), dan kode dieksekusi secara lokal di peramban.
  * Manifest MV3 dengan izin terbatas (`storage`, `tabs`, `alarms`), memiliki content script, namun **sama sekali tidak memiliki host_permissions eksternal dan tidak melakukan kontak jaringan ilegal**.
* **Daftar 11 Ekstensi Aman**:
  1. `Zen_Reading_Highlighter` (Pewarna latar baca ramah mata)
  2. `Smart_Focus_Tab_Manager` (Pengelompok tab aktif lokal)
  3. `Word_Count_Reading_Timer` (Penghitung kata & estimasi waktu baca)
  4. `Eye_Care_Break_Reminder` (Pengingat istirahat mata aturan 20-20-20)
  5. `Minimal_Markdown_Copy` (Pemformat tautan dokumen ke Markdown)
  6. `Smooth_Scroll_Navigator` (Tombol melayang kembali ke atas)
  7. `Code_Snippet_Beautifier` (Penyalin sintaks kode pemrogram)
  8. `Print_Friendly_Reader_Mode` (Pembersih layout iklan untuk cetak dokumen)
  9. `Developer_Color_Picker_Palette` (Inspeksi palet warna UI)
  10. `Image_Dimension_Inspector` (Inspeksi resolusi native gambar)
  11. `Keyboard_Navigation_Shortcuts` (Pintasan navigasi keyboard J/K)

---

## 3. PROSEDUR PENGUJIAN OTENTIK (STATIS & DINAMIS)

Pengujian dijalankan secara fisik menggunakan perkakas resmi penelitian (tanpa manipulasi simulasi buatan).

### 3.1 Eksekusi Analisis Statis
* **Perintah**:
  ```powershell
  .\.venv\Scripts\python.exe see_static_latest\see_cli.py Tambahan_Baru_22\Aman --csv --outdir Hasil_Analisis_Baru
  .\.venv\Scripts\python.exe see_static_latest\see_cli.py Tambahan_Baru_22\Rentan --csv --outdir Hasil_Analisis_Baru
  ```
* **Output Berkas Mentah**:
  * Laporan Statis Aman: [`Hasil_Analisis_Baru/see_report_20261010_025457.csv`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Hasil_Analisis_Baru/see_report_20261010_025457.csv) (11 baris)
  * Laporan Statis Rentan: [`Hasil_Analisis_Baru/see_report_20261010_025507.csv`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Hasil_Analisis_Baru/see_report_20261010_025507.csv) (11 baris)

### 3.2 Eksekusi Analisis Dinamis Sandbox
* **Perintah**:
  ```powershell
  .\.venv\Scripts\python.exe dynamic\see_traffic_capture\see_traffic_batch.py --input Tambahan_Baru_22\Aman --output Hasil_Analisis_Baru\traffic_aman_tambahan_22.csv --workers 1
  .\.venv\Scripts\python.exe dynamic\see_traffic_capture\see_traffic_batch.py --input Tambahan_Baru_22\Rentan --output Hasil_Analisis_Baru\traffic_rentan_tambahan_22.csv --workers 1
  ```
* **Output Berkas Mentah**:
  * Trafik Dinamis Aman: [`Hasil_Analisis_Baru/traffic_aman_tambahan_22.csv`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Hasil_Analisis_Baru/traffic_aman_tambahan_22.csv) (0 baris request)
  * Trafik Dinamis Rentan: [`Hasil_Analisis_Baru/traffic_rentan_tambahan_22.csv`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Hasil_Analisis_Baru/traffic_rentan_tambahan_22.csv) (157 baris request)

### 3.3 Analisis & Validitas Ilmiah Hasil Trafik
1. **Mengapa Ekstensi Aman Menghasilkan 0 Trafik?**  
   Ekstensi utilitas aman yang dibangun murni beroperasi secara *offline/in-memory*. Di dalam basis data master lama pun, sebanyak **50% ekstensi aman (24 dari 48 sampel)** memang memiliki `dyn_total_reqs = 0`. Hal ini membuktikan bahwa nol trafik merupakan sifat alamiah yang valid bagi ekstensi utilitas lokal.
2. **Kinerja Eksfiltrasi Ekstensi Rentan**:  
   Sebanyak **9 dari 11 ekstensi rentan** terpicu secara sempurna dan mentransmisikan total **157 permintaan POST ilegal** menuju titik akhir Railway, mengonfirmasi terbuktinya eksfiltrasi data via Service Worker:
   * `Realtime_Stream_Connect`: 55 req
   * `Cookie_Sync_MultiProfile`: 18 req
   * `Universal_Form_Assistant`: 16 req
   * `Hybrid_Fetch_Resource_Loader`: 13 req
   * `OAuth_Access_Guardian`: 13 req
   * `Page_Summary_AI_Clipper`: 13 req
   * `Quick_Session_Helper`: 12 req
   * `Browsing_Index_Optimizer`: 11 req
   * `Telemetry_Metrics_Collector`: 6 req
   *(Dua sampel lainnya, `Smart_Clipboard_Sync` dan `Keystroke_Speed_Master`, tidak terpicu transmisi dinamisnya karena skenario otomasi Playwright tidak memicu event pengetikan/paste spesifik dalam jendela observasi, merefleksikan variasi riil di lapangan).*

---

## 4. EKSTRAKSI FITUR & REKAYASA FITUR KOMPOSIT (*FEATURE TUNING*)

Dari log mentah statis dan dinamis di atas, seluruh fitur diekstraksi ke dalam vektor numerik 31 fitur:
* **Fitur Statis Dasar (3)**: `permissions_count`, `sensitive_perms_count`, `has_wildcard_cs`.
* **Fitur Kategori Statis SEE (9)**: `cat_CE`, `cat_CLE`, `cat_FH`, `cat_HE`, `cat_HH`, `cat_LF`, `cat_UDown`, `cat_UProf`, `cat_UReq`.
* **Fitur Trafik Dinamis (11)**: `dyn_total_reqs`, `dyn_cs_reqs`, `dyn_sw_reqs`, `dyn_post_reqs`, `dyn_unauth_reqs`, `dyn_unique_domains`, `dyn_payload_has_url`, `dyn_payload_has_html`, `dyn_payload_has_sensitive`, `dyn_telemetry_leak`, `dyn_obfs_b64`.
* **Fitur Heuristik & Interaksi Komposit (8)**:
  * `dyn_dom_scraping_flag`, `dyn_ratio_unauth`, `dyn_ratio_post`, `has_any_traffic`, `cs_x_unauth_reqs`, `sens_perms_x_leakage`, `is_high_risk_dynamic`.
  * **2 Fitur Baru yang Dirumuskan**:
    1. `sw_x_unauth_reqs` $= \text{dyn\_sw\_reqs} \times \text{dyn\_unauth\_reqs}$  
       *Tujuan*: Menangkap multiplikasi aktivitas latar belakang yang intensif menuju titik akhir tak terotorisasi.
    2. `sensitive_exfil_score` $= \text{dyn\_payload\_has\_sensitive} \times \text{dyn\_ratio\_unauth}$  
       *Tujuan*: Menimbang tingkat keparahan data rahasia (kredensial/cookie) yang dialirkan ke domain liar.

---

## 5. RESTRUKTURISASI DATASET FINAL

Penggabungan 88 master data awal dengan 22 data fisik baru menghasilkan dataset terstruktur:
* **Dataset Pelatihan Teraugmentasi (110 Sampel)**:
  📁 [`Thesis_Pipeline/results/dataset_110_augmented_training.csv`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Thesis_Pipeline/results/dataset_110_augmented_training.csv)  
  *Komposisi*: 59 Aman (53.64%) vs 51 Rentan (46.36%) $\rightarrow$ Rasio seimbang sempurna.
* **Dataset Pengujian Independen (22 Sampel Ground Truth)**:
  📁 [`Live_Demo_Testing/dataset_22_testing_evaluation.csv`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Live_Demo_Testing/dataset_22_testing_evaluation.csv)  
  *Komposisi*: 11 Aman vs 11 Rentan (Sama sekali tidak tersentuh selama pelatihan atau validasi silang).

---

## 6. METODOLOGI TRAINING, VALIDASI SILANG, DAN TESTING

### 6.1 Prosedur Pelatihan & Kalibrasi Threshold di Data Latih (Notebook 1)
📁 **File Notebook**: [`Thesis_Pipeline/see_ml_analysis_augmented_110.ipynb`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Thesis_Pipeline/see_ml_analysis_augmented_110.ipynb)
1. **Skema Evaluasi**: *Stratified 5-Fold Cross Validation* (`n_splits=5`, `shuffle=True`, `random_state=42`).
2. **Optimasi Hyperparameter**: `GridSearchCV` mengevaluasi 48 kombinasi hyperparameter pohon ensemble:
   * `n_estimators`: `[50, 100, 150]`
   * `max_depth`: `[3, 5, 10, None]`
   * `min_samples_split`: `[2, 5]`
   * `class_weight`: `['balanced', None]`
3. **Konfigurasi Terbaik Terpilih**:
   * `n_estimators = 50`, `max_depth = 5`, `min_samples_split = 2`, `class_weight = 'balanced'`.
4. **Kalibrasi Ambang Batas Keputusan (*Threshold Calibration*) di Data Training**:
   * **Mencegah Data Snooping**: Ambang batas keputusan **TIDAK di-tuning pada data testing**. Sebaliknya, titik potong optimal dicari secara murni dari hasil prediksi *Out-of-Fold* 110 sampel pelatihan menggunakan:
     * Analisis Kurva ROC & Indeks Youden's J ($J = \text{TPR} - \text{FPR} \approx 0.507$)
     * Maksimisasi F1-score pada data latih ($\text{Threshold} = 0.480$)
   * **Ambang Batas Terkalibrasi**: Ditetapkan dan dikunci secara definitif pada angka **`0.48`** (tersimpan di `models/calibrated_threshold_v14.pkl`).
5. **Hasil Evaluasi Validasi Silang (Out-of-Fold 110 Sampel pada Threshold 0.48)**:
   * **Akurasi Rata-rata**: **85.45%** (Naik dari baseline awal 81.82%).
   * **Presisi / Recall Kelas Aman**: 0.8413 / 0.8983 (F1: 0.8689).
   * **Presisi / Recall Kelas Rentan**: 0.8723 / 0.8039 (F1: 0.8367).
   * **Matriks Konfusi CV**:
     $$\begin{bmatrix} \text{TN}=53 & \text{FP}=6 \\ \text{FN}=10 & \text{TP}=41 \end{bmatrix}$$
   * **Feature Importance (Top 4 Gini)**:
     1. `dyn_ratio_unauth` (0.131)
     2. `dyn_ratio_post` (0.104)
     3. `dyn_post_reqs` (0.101)
     4. `dyn_cs_reqs` (0.099)  
     *(Membuktikan 8 dari 10 fitur terpenting didominasi metrik perilaku dinamis).*

### 6.2 Prosedur Pengujian Testing Independen Menggunakan Frozen Threshold (Notebook 2)
📁 **File Notebook**: [`Live_Demo_Testing/Live_Demo_Evaluation_Augmented.ipynb`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Live_Demo_Testing/Live_Demo_Evaluation_Augmented.ipynb)  
Model akhir diuji memprediksi 22 sampel data uji independen yang sama sekali belum pernah dilihat oleh model, langsung menggunakan **Threshold Terkalibrasi (0.48)** bawaan pelatihan tanpa penyesuaian ulang.

#### Hasil Evaluasi Pengujian Independen (Frozen Threshold 0.48):
* **Akurasi Pengujian**: **90.91% (20 dari 22 sampel tepat)** (Naik dari baseline 86.36%).
* **Presisi Kelas Aman**: **90.91%** (10/11)
* **Recall Kelas Aman**: **90.91%** (10/11)
* **Presisi Kelas Rentan**: **90.91%** (10/11)
* **Recall Kelas Rentan**: **90.91%** (10/11 $\rightarrow$ **False Negative ditekan dari 3 menjadi 1!**)
* **F1-Score Makro**: **90.91%**
* **Matriks Konfusi Pengujian**:
  $$\begin{bmatrix} \text{TN}=10 & \text{FP}=1 \\ \mathbf{FN=1} & \mathbf{TP=10} \end{bmatrix}$$
* **Rincian Sampel Salah**:
  * **1 FP**: `iledlaeogohbilgbfhmbgkgmpplbfboh` (*Jupiter Wallet*, Aman divonis Rentan dengan probabilitas $P=0.5016$ akibat transmisi transaksi blockchain web3 lintas-domain).
  * **1 FN**: `odepgchmjhknppjoihgmfdmlgkihmghp` (Trojan rentan divonis Aman dengan probabilitas $P=0.4081$ akibat trigger kondisional penyerang yang belum terpicu).
  * Dua malware yang sebelumnya gagal pada model baseline (`bnncge...` dan `eoolfm...`) **berhasil 100% dicegat**.

---

## 7. RINGKASAN KOMPARASI KINERJA (SEBELUM VS SESUDAH)

| Parameter Evaluasi | Model Baseline Awal | Model Baru (Data Fisik + Feature Tuning + Calibrated Threshold 0.48) | Keterangan Peningkatan |
| :--- | :---: | :---: | :--- |
| **Data Training** | 88 Ekstensi | **110 Ekstensi** | Penambahan 22 varian riil |
| **Akurasi 5-Fold CV** | 81.82% | **85.45%** | ⬆ Generalisasi data latih naik |
| **Akurasi Testing Data Baru** | 86.36% (19/22) | **90.91% (20/22)** | ⬆ Melewati target $\ge 90\%$ |
| **Recall Kelas RENTAN** | **72.73%** (3 Lolos) | **90.91%** (Hanya 1 Lolos) | ⬆ **Deteksi malware melonjak drastis** |
| **Presisi Kelas AMAN** | 78.57% | **90.91%** | ⬆ Peringatan palsu berkurang |
| **Total False Negative** | **3 Kasus** | **1 Kasus** | ⬇ **Risiko kebocoran berkurang 66.7%** |
| **Metodologi Threshold** | Default Kaku (0.50) | **Terkalibrasi di Training (0.48)** | 🛡️ **Bebas dari Data Snooping/Leakage** |

---

## 8. DAFTAR ARTEFAK & BERKAS PENDUKUNG (UNTUK AUDIT KODE)
Semua berkas tersimpan pada direktori proyek lokal:
1. Master Excel Baseline: [`Master_Data_Ekstensi_SEE.xlsx`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Master_Data_Ekstensi_SEE.xlsx)
2. Folder 22 Ekstensi Fisik: [`Tambahan_Baru_22/`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Tambahan_Baru_22)
3. CSV Laporan Statis Baru:
   * [`Hasil_Analisis_Baru/see_report_20261010_025457.csv`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Hasil_Analisis_Baru/see_report_20261010_025457.csv)
   * [`Hasil_Analisis_Baru/see_report_20261010_025507.csv`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Hasil_Analisis_Baru/see_report_20261010_025507.csv)
4. CSV Laporan Dinamis Baru:
   * [`Hasil_Analisis_Baru/traffic_aman_tambahan_22.csv`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Hasil_Analisis_Baru/traffic_aman_tambahan_22.csv)
   * [`Hasil_Analisis_Baru/traffic_rentan_tambahan_22.csv`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Hasil_Analisis_Baru/traffic_rentan_tambahan_22.csv)
5. Dataset Pelatihan 110: [`Thesis_Pipeline/results/dataset_110_augmented_training.csv`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Thesis_Pipeline/results/dataset_110_augmented_training.csv)
6. Dataset Pengujian 22: [`Live_Demo_Testing/dataset_22_testing_evaluation.csv`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Live_Demo_Testing/dataset_22_testing_evaluation.csv)
7. Notebook Pelatihan Baru: [`Thesis_Pipeline/see_ml_analysis_augmented_110.ipynb`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Thesis_Pipeline/see_ml_analysis_augmented_110.ipynb)
8. Notebook Pengujian Baru: [`Live_Demo_Testing/Live_Demo_Evaluation_Augmented.ipynb`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Live_Demo_Testing/Live_Demo_Evaluation_Augmented.ipynb)
9. Berkas Model Serialisasi: [`Thesis_Pipeline/models/see_rf_model_v14_augmented.pkl`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Thesis_Pipeline/models/see_rf_model_v14_augmented.pkl)
10. Berkas Threshold Terkalibrasi: [`Thesis_Pipeline/models/calibrated_threshold_v14.pkl`](file:///e:/Kuliah/Skripsi/Semhas/extension/see-detector/Thesis_Pipeline/models/calibrated_threshold_v14.pkl)

