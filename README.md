# SEE Detector

**Sistem Deteksi *Stealth Extension Exfiltration* (SEE) pada Ekstensi Google Chrome Menggunakan Analisis Hibrida dan Random Forest Classifier.**

Skripsi — Program Studi Ilmu Komputer, Universitas Sumatera Utara.

---

## Ringkasan Penelitian
- **Dataset:** 132 Ekstensi (110 Data Training/CV + 22 Data Testing Independen)
- **Pendekatan:** Analisis Hibrida (Statis Manifest/AST JavaScript + Dinamis Traffic Capture via Playwright/CDP)
- **Model Final:** Random Forest (`V14 Augmented`, 31 fitur gabungan, *calibrated threshold* `0.48`)
- **Performa Uji Independen:** Akurasi **90,91%** (5-Fold Cross Validation: **85,45%**)

---

## Struktur Direktori Utama

```text
see-detector/
├── DATASET_DAN_SISTEM_SEE_SKRIPSI_FINAL/   # Paket terstruktur final untuk Skripsi & Sidang
│   ├── 01_Master_Dataset/                  # Master Excel (132 ekstensi) & CSV (110 train / 22 test)
│   ├── 03_Model_Machine_Learning/          # Model RF final (.pkl), feature_names, threshold
│   ├── 04_Notebook_Eksperimen_Resmi/       # Notebook Training/CV & Live Demo Testing 22 data
│   ├── 05_Aplikasi_Implementasi/           # Salinan kode Web App & Chrome Extension
│   └── 06_Dokumentasi_dan_Panduan_Sidang/  # Metodologi & dokumentasi lengkap penelitian
├── web_v3_premium/                         # Aplikasi Web Detector (Flask) — jalankan dari root repo
├── see_protector_extension/                # Ekstensi Chrome pelindung pengguna (Load Unpacked)
├── see_static_latest/                      # Engine & CLI analisis statis (Manifest + AST JS)
├── dynamic/see_traffic_capture/            # Runner analisis dinamis (Playwright + CDP)
├── extractor/                              # Ekstraktor .crx / .zip & manifest parser
├── config/                                 # Konfigurasi pipeline
├── Thesis_Pipeline/                        # Skrip pipeline ML & model terlatih (models/)
├── Simulasi_3_Serangan_VM/                 # 3 skenario simulasi serangan SEE untuk demo
├── requirements.txt                        # Daftar dependensi Python
└── README.md
```

> **Catatan Dataset Fisik:** Folder berkas fisik `.crx` / source code 132 ekstensi (`02_Berkas_Fisik_Ekstensi_132/`) dan folder raw `data/` tidak disertakan di GitHub karena ukurannya melebihi batas repositori Git standar. Seluruh fitur hasil ekstraksi, dataset CSV/Excel, model terlatih, dan aplikasi tetap tersedia lengkap sehingga eksperimen ML maupun pengujian ekstensi baru dapat langsung dijalankan.

---

## Panduan Menjalankan dari Device Lain (Windows / macOS / Linux)

### 1. Clone Repositori & Siapkan Virtual Environment
```bash
git clone https://github.com/welmnlg/see-detector.git
cd see-detector
python -m venv .venv
```

Aktifkan virtual environment:
- **Windows (PowerShell):**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **Windows (CMD):**
  ```cmd
  .venv\Scripts\activate.bat
  ```
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

### 2. Install Dependensi & Browser Playwright
```bash
pip install -r requirements.txt
playwright install chromium
```

---

## Cara Menggunakan

### A. Menjalankan Web Detector (Analisis Hibrida Real-Time)
Jalankan dari **root folder** `see-detector/`:
```bash
python web_v3_premium/app.py
```
Buka browser dan akses `http://localhost:5000`, lalu unggah file `.zip` atau `.crx` ekstensi untuk dianalisis.

### B. Mereproduksi Eksperimen Machine Learning (Jupyter Notebook)
Buka notebook resmi di `DATASET_DAN_SISTEM_SEE_SKRIPSI_FINAL/04_Notebook_Eksperimen_Resmi/`:
1. `01_Training_and_Evaluation_110.ipynb` — Training GridSearchCV, 5-Fold Cross Validation, dan kalibrasi threshold.
2. `02_Live_Demo_Testing_22.ipynb` — Pengujian model pada 22 data uji independen (Akurasi 90,91%).

Pastikan kernel Jupyter diarahkan ke `.venv` yang sudah dibuat.

### C. Menjalankan Analisis Statis via CLI
```bash
python see_static_latest/see_cli.py <path_folder_atau_zip_ekstensi>
```

### D. Memasang Ekstensi Pelindung (`SEE Protector`) di Chrome
1. Buka `chrome://extensions/` di Google Chrome.
2. Aktifkan **Developer mode** (pojok kanan atas).
3. Klik **Load unpacked** dan pilih folder `see_protector_extension/`.

---

## Dokumentasi Penelitian
Detail lengkap metodologi, *error analysis*, dan penambahan data tersedia di:
- [DOKUMENTASI_LENGKAP_PENELITIAN_SKRIPSI.md](DOKUMENTASI_LENGKAP_PENELITIAN_SKRIPSI.md)
- [METODOLOGI_PENELITIAN.md](METODOLOGI_PENELITIAN.md)
- [DATASET_DAN_SISTEM_SEE_SKRIPSI_FINAL/README_STRUKTUR_PENELITIAN.md](DATASET_DAN_SISTEM_SEE_SKRIPSI_FINAL/README_STRUKTUR_PENELITIAN.md)

## Referensi
- Lim, Y., Yaacob, S., et al. (2025). *Stealth Extension Exfiltration (SEE) Attacks: Stealing User Data without Permissions via Browser Extensions.*
