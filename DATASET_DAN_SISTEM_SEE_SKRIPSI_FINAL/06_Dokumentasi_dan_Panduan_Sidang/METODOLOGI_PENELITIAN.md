# Metodologi Penelitian: Deteksi Serangan Stealth Extension Exfiltration (SEE) pada Ekstensi Peramban Chrome Menggunakan Analisis Statis, Dinamis, dan Machine Learning

> **Dokumen Referensi Teknis — Skripsi 221402036**
> Terakhir diperbarui: Agustus 2026

---

## Daftar Isi

1. [Gambaran Umum Sistem](#1-gambaran-umum-sistem)
2. [Pengumpulan Data & Dataset](#2-pengumpulan-data--dataset)
3. [Metodologi Analisis Statis](#3-metodologi-analisis-statis)
4. [Metodologi Analisis Dinamis](#4-metodologi-analisis-dinamis)
5. [Pipeline Machine Learning](#5-pipeline-machine-learning)
6. [Arsitektur Aplikasi Web & Ekstensi Pendeteksi](#6-arsitektur-aplikasi-web--ekstensi-pendeteksi)
7. [Pengujian Sistem (Live Demo Testing)](#7-pengujian-sistem-live-demo-testing)
8. [Ringkasan Hasil & Evaluasi](#8-ringkasan-hasil--evaluasi)

---

## 1. Gambaran Umum Sistem

### 1.1 Latar Belakang Masalah

Serangan *Stealth Extension Exfiltration* (SEE) adalah jenis serangan siber di mana ekstensi peramban (*browser extension*) yang tampak sah diam-diam mencuri data pengguna — seperti cookie sesi, riwayat penjelajahan, kredensial login, isi clipboard, dan file lokal — kemudian mengirimkannya ke server eksternal tanpa sepengetahuan pengguna. Keunikan serangan SEE terletak pada kemampuannya beroperasi **tanpa memerlukan izin khusus** yang biasanya diminta oleh ekstensi berbahaya konvensional.

### 1.2 Tujuan Penelitian

Membangun sistem deteksi otomatis berbasis **tiga pilar analisis**:
1. **Analisis Statis** — Membedah kode sumber (manifest.json + file JavaScript) tanpa menjalankan ekstensi.
2. **Analisis Dinamis** — Menjalankan ekstensi di dalam *sandbox* Chromium terisolasi dan merekam seluruh lalu lintas jaringan selama 8 skenario interaksi manusia.
3. **Machine Learning** — Menggabungkan fitur statis dan dinamis untuk mengklasifikasikan ekstensi sebagai AMAN atau RENTAN menggunakan algoritma Random Forest.

### 1.3 Arsitektur Umum Sistem

Diagram berikut mengilustrasikan alur keseluruhan (*end-to-end*) sistem pendeteksi serangan SEE dari akuisisi data hingga klasifikasi akhir menggunakan *Machine Learning*:

```mermaid
graph TD
    A([Data Acquisition<br>1.033 Ekstensi]) --> PRE
    
    subgraph PRE [Preprocessing]
        B[Ekstraksi & Dekompilasi CRX] --> C[Data Labeling<br>Aman vs Rentan]
        C --> D[Pembersihan Missing Value<br>Imputasi NaN ke 0]
    end
    
    PRE --> FE
    
    subgraph FE [Feature Extraction & Engineering]
        E[Analisis Statis] -->|Manifest & AST JS| G[Fitur Statis & Kategori SEE<br>12 Fitur]
        F[Analisis Dinamis Sandbox] -->|CDP + Playwright| H[Metrik Trafik & Interaksi<br>17 Fitur]
        G --> I[Agregasi 29 Fitur]
        H --> I
        I --> J[Pencegahan Feature Leakage<br>Penghapusan IoC, ID, & Label]
    end
    
    FE --> SPLIT{Stratified Split<br>Dataset}
    
    SPLIT -- "Data Training (80%)" --> TR[Data Training]
    SPLIT -- "Data Testing (20%)" --> TE[Data Testing]
    
    subgraph ML [Pelatihan Machine Learning]
        TR --> CV[5-Fold Stratified<br>Cross-Validation]
        CV --> HT[Hyperparameter Tuning<br>GridSearchCV]
        HT --> RF[Random Forest Classifier<br>n_estimators=150, max_depth=5]
    end
    
    RF --> MODEL([Learned Model / pkl])
    
    TE --> EVAL[Evaluasi Model<br>Confusion Matrix & ROC-AUC]
    MODEL --> EVAL
    
    EVAL --> DEP
    
    subgraph DEPLOY [Deployment System]
        DEP[Sistem Pendeteksi SEE]
        DEP --> W[Flask Web Application]
        DEP --> EX[Browser Extension UI]
    end
    
    DEPLOY --> OUT([Output Klasifikasi:<br>Aman / Rentan SEE])
    
    style TR stroke:#f1c40f,stroke-width:2px,fill:#fcf3cf
    style TE stroke:#3498db,stroke-width:2px,fill:#d6eaf8
    style MODEL fill:#d5f5e3,stroke:#2ecc71,stroke-width:2px
```

---

## 2. Pengumpulan Data & Dataset

### 2.1 Ringkasan Dataset

| Kategori | Lokasi | Jumlah Ekstensi | Format |
|---|---|:---:|---|
| **Training — Aman** | `data/dataset/aman_see/` | **48** | Folder ekstensi *unpacked* |
| **Training — Rentan** | `data/dataset/rentan_see/` | **40** | Folder ekstensi *unpacked* |
| **Pengujian — Aman** | `Live_Demo_Testing/Aman/` | **11** | Folder ekstensi *unpacked* + CSV trafik |
| **Pengujian — Rentan** | `Live_Demo_Testing/Rentan/` | **11** | Folder ekstensi *unpacked* + CSV trafik |
| **Total** | — | **110** | — |

**Distribusi Data Training:**
- Kelas 0 (Aman / *Benign*): 48 ekstensi (54,55%)
- Kelas 1 (Rentan / *Malicious*): 40 ekstensi (45,45%)
- Distribusi relatif seimbang (*balanced*), ideal untuk klasifikasi biner.

### 2.2 Sumber & Proses Pengumpulan Data Training

#### A. Data Aman (`aman_see/` — 48 Ekstensi)

Data ekstensi aman dikumpulkan dari **Chrome Web Store** yang merupakan repositori resmi ekstensi peramban Google Chrome. Ekstensi dipilih berdasarkan kriteria:
- Telah dipublikasikan di Chrome Web Store dan lolos tinjauan keamanan Google.
- Memiliki jumlah pengguna yang signifikan dan peringkat positif.
- Memiliki fungsionalitas yang sah dan terdokumentasi.
- Tidak menunjukkan tanda-tanda eksfiltrasi data.

**Contoh ekstensi aman yang dikumpulkan:**
| No | Nama Ekstensi | ID |
|:---:|---|---|
| 1 | AHA Music - Song Finder for Browser | `dpacanjfikmhoddligfbehkpomnbgblf` |
| 2 | Clockify Time Tracker | `pmjeegjhjdlccodhacdgbgfagbpmccpe` |
| 3 | easyScholar | `njgedjcccpcfmjecccaajkjiphpddfji` |
| 4 | Google Voice (by Google) | — |
| 5 | Video Speed Controller | — |

**Konvensi penamaan folder:**
1. Format standar: `<Nama>__<ID 32-karakter>_v<Versi>` (contoh: `AHA Music - Song Finder for Browser__dpacanjfikmhoddligfbehkpomnbgblf_v2.0.6`)
2. ID Chrome mentah 32 karakter (contoh: `aapbdbdomjkkjkaonfhkkikfgjllcleb`)
3. Format nama dengan underscore (contoh: `Google_Voice_(by_Google)`)

#### B. Data Rentan (`rentan_see/` — 40 Ekstensi)

Data ekstensi rentan dikumpulkan dari **empat sumber** berbeda untuk memastikan keberagaman vektor serangan:

**Sumber 1: Ekstensi PoC (*Proof of Concept*) Sintetis — 13 Ekstensi**

Ekstensi buatan sendiri yang mengimplementasikan skenario serangan SEE spesifik berdasarkan taksonomi dari paper penelitian Lim et al.:

| No | Kode PoC | Vektor Serangan |
|:---:|---|---|
| 1 | `poc21-webrtc-ip-leak` | Kebocoran alamat IP melalui WebRTC |
| 2 | `poc22-clipboard-sync` | Sinkronisasi/pencurian isi clipboard |
| 3 | `poc23-stealth-keylogger` | Pencatatan ketukan tombol tersembunyi |
| 4 | `poc24-websocket-exfil` | Eksfiltrasi data melalui WebSocket |
| 5 | `poc25-drive-uploader` | Pengunggahan file ke cloud storage tanpa izin |
| 6 | `poc26-canvas-fingerprint` | Sidik jari (*fingerprinting*) perangkat via Canvas API |
| 7 | `poc27-local-file-reader` | Pembacaan file lokal rahasia |
| 8 | `poc28-invisible-autofill` | Penangkapan data *autofill* kredensial |
| 9 | `poc29-header-manipulator` | Manipulasi header HTTP |
| 10 | `poc30-silent-pdf-gen` | Pembuatan PDF tersembunyi dari data sensitif |
| 11 | `poc31-history-scraper` | Pencurian riwayat penjelajahan |
| 12 | `poc32-storage-thief` | Pencurian data *localStorage* / *sessionStorage* |
| 13 | `poc33-affiliate-swap` | Penggantian tautan afiliasi (*affiliate hijacking*) |

**Sumber 2: Ekstensi Trojan (*Trojanized Extensions*) — 10 Ekstensi**

Ekstensi sah yang telah dimodifikasi dengan menyuntikkan (*inject*) muatan berbahaya ke dalam kode sumbernya. Tujuannya adalah menguji apakah sistem dapat mendeteksi eksfiltrasi pada ekstensi yang sudah terpasang dan dipercaya pengguna:

| No | Kode Trojan | Basis Ekstensi | Jenis Serangan |
|:---:|---|---|---|
| 1 | `trojan_01_careerflow_profiling` | CareerFlow | Pelacakan profil pengguna |
| 2 | `trojan_02_clockify_profiling` | Clockify | Pelacakan profil pengguna |
| 3 | `trojan_03_yoroi_cookie` | Yoroi Wallet | Pencurian cookie |
| 4 | `trojan_04_hashpack_cookie` | HashPack Wallet | Pencurian cookie |
| 5 | `trojan_05_ahamusic_file` | AHA Music | Akses file lokal |
| 6 | `trojan_06_deepl_file` | DeepL Translator | Akses file lokal |
| 7 | `trojan_07_coldturkey_hijack` | Cold Turkey Blocker | Pembajakan HTTP |
| 8 | `trojan_08_hunter_hijack` | Hunter.io | Pembajakan HTTP |
| 9 | `trojan_09_trim_download` | Trim | Manipulasi unduhan |
| 10 | `trojan_10_vimeo_download` | Vimeo Record | Manipulasi unduhan |

**Sumber 3: PoC Eksfiltrasi Lanjutan V4 — 9 Ekstensi**

Generasi keempat PoC yang mengimplementasikan teknik eksfiltrasi lebih canggih dan sulit terdeteksi:

| No | Kode V4 | Teknik Eksfiltrasi |
|:---:|---|---|
| 1 | `v4_poc1-user-profile-fetch` | Pengiriman profil pengguna via Fetch API |
| 2 | `v4_poc2-cookie-websocket` | Pencurian cookie melalui kanal WebSocket |
| 3 | `v4_poc3-pixel-query-leak` | Kebocoran data melalui parameter piksel pelacak |
| 4 | `v4_poc4-dom-screenshot` | Tangkapan layar DOM tersembunyi |
| 5 | `v4_poc5-audio-domain-inherit` | Penyadapan audio via WebRTC |
| 6 | `v4_poc6-silent-malvertising` | Injeksi iklan berbahaya (*malvertising*) |
| 7 | `v4_poc7-hybrid-storage-scraping` | Pencurian data penyimpanan lintas-domain |
| 8 | `v4_poc8-local-file-exfil` | Eksfiltrasi file lokal |
| 9 | `v4_poc9-download-hijacker` | Pembajakan proses unduhan |

**Sumber 4: Ekstensi Berbahaya Nyata (*In-the-Wild*) — 8 Ekstensi**

Ekstensi yang benar-benar ditemukan di alam liar sebagai malware dan telah dihapus dari Chrome Web Store:

| No | ID Ekstensi | Nama (jika diketahui) |
|:---:|---|---|
| 1 | `cnmbailpgmdagpofalkeoeooefdkjfdl` | Wallet Highlighter Crypto |
| 2 | `dnneokphfalflgkbijimhkhnfdnbiknh` | Chill |
| 3 | `hmccfhejfgfjkmmmmhmlnhkoidinlaab` | JustDone AI Writing Assistant |
| 4 | `okfhhlbflgmnjaenclbikcgbieenpmmb` | Ascendion VisitE |
| 5-8 | ID 32-karakter lainnya | — |

### 2.3 Sumber & Proses Pengumpulan Data Pengujian

#### A. Data Pengujian Aman (`Live_Demo_Testing/Aman/` — 11 Ekstensi)

Ekstensi aman untuk pengujian dipilih dari Chrome Web Store dengan variasi fungsionalitas:

| No | ID Ekstensi | Nama |
|:---:|---|---|
| 1 | `dbfoemgnkgieejfkaddieamagdfepnff` | 2FAS Auth - Two Factor Authentication |
| 2 | `egmgebeelgaakhaoodlmnimbfemfgdah` | Redirect Blocker |
| 3 | `fgmbnmjmbjenlhbefngfibmjkpbcljaj` | Highlight This |
| 4 | `idlepjdnhiagmieafhenbeaacbgiolde` | Auto Clicker |
| 5 | `kbfnbcaeplbcioakkpcpgfkobkghlhen` | Grammarly |
| 6-11 | ID 32-karakter lainnya | — |

**File pendukung:** `traffic_aman.csv` (255,8 KB — berisi 112 log permintaan HTTP/HTTPS yang direkam saat pengujian dinamis).

#### B. Data Pengujian Rentan (`Live_Demo_Testing/Rentan/` — 11 Ekstensi)

Ekstensi rentan untuk pengujian dengan berbagai vektor serangan SEE:

| No | ID Ekstensi | Deskripsi Serangan |
|:---:|---|---|
| 1 | `aefnhblheiipdmabgpokemoockkkmall` | Penggantian muatan unduhan (*download payload replacement*) |
| 2 | `bahjnakiionbepnlbogdkojcehaeefnp` | Pemanenan kredensial *autofill* & token *localStorage* |
| 3 | `bnncgecfpjfbamjfbfpemnnjohnfcliakf` | Pemuatan berkas beruntun (*multi-stage dropper*) |
| 4 | `djlkndgbafhibbllpfcmaokmmgmjlfdl` | Pencurian riwayat pencarian & SERP |
| 5 | `ekhceieakefcgimbkofponkedbmglmhp` | Pembacaan file konfigurasi & kredensial lokal |
| 6-11 | ID lainnya | Injeksi formulir, WebSocket exfil, telemetri C2, dll. |

**File pendukung:**
- `traffic_rentan.csv` (263,1 KB — berisi 184 log eksfiltrasi dengan muatan mengarah ke server C2 `see-serv-production.up.railway.app`).
- `ground_truth.csv` — Pemetaan 22 ID ekstensi pengujian ke label kebenaran (*ground truth*): `AMAN` vs `RENTAN`.

### 2.4 Sumber Data Pendukung Lainnya

| Sumber Data | Lokasi | Deskripsi |
|---|---|---|
| Dataset ML Tabular | `data/features/dataset.csv` | 1.034 sampel × 87 kolom fitur |
| Repositori CRX | `data/crx_downloads/` | 800+ file `.crx` mentah |
| Daftar Intelijen Ancaman | `data/see_filtered_candidates.csv` | 3.384 kandidat ekstensi berbahaya |
| Daftar Malware Chrome/Edge | `data/malicious_extensions_detailed.csv` | 3.048 ekstensi dengan alasan penghapusan |

---

## 3. Metodologi Analisis Statis

### 3.1 Gambaran Umum

Analisis statis dilakukan oleh modul `see_engine.py` — sebuah mesin analisis mandiri (*self-contained*) yang mengekstraksi fitur keamanan dari kode sumber ekstensi **tanpa menjalankannya**. Mesin ini beroperasi dalam **6 fase pipeline** deterministik.

**Berkas utama:** `see_static_latest/see_engine.py` (42.812 bytes)

### 3.2 Pipeline Analisis Statis

```
[Input .crx / .zip / Folder]
         │
         ▼
  1. EKSTRAKSI EKSTENSI (extract_extension)
     → Cari ZIP Magic Header (PK\x03\x04), lewati header CRX biner
     → Ekstrak isi arsip ke direktori kerja sementara
         │
         ├────────────────────────────────┐
         ▼                                ▼
  2. PARSING MANIFEST              3. PEMINDAIAN REGEX JS
     (parse_manifest)                 (scan_js_files)
     → Izin (MV2 & MV3)              → 37+ pola regex sintaktis
     → Pola host & cakupan           → API HTTP & vektor eksfiltrasi
     → Aturan content script          → API DOM & Ekstensi sensitif
     → Background / SW / DNR          → Konteks ±4 baris kode
     → Resolusi lokalisasi            → Flag korelasi perilaku
         │                                │
         └──────────┬─────────────────────┘
                    ▼
  4. KLASIFIKASI KATEGORI SEE (classify_and_score)
     → Evaluasi 9 heuristik kategori SEE
         │
         ▼
  5. PENILAIAN RISIKO & EVALUASI SEVERITAS
     → Hitung skor bobot + bonus obfuscation
     → Petakan ke tier: RENTAN (≥61), MENENGAH (31-60), AMAN (<31)
         │
         ▼
  6. SINTESIS LAPORAN (analyze_extension_dir)
     → Hasilkan dictionary terstruktur lengkap
```

### 3.3 Konstanta Konfigurasi & Pemodelan Ancaman

#### A. Izin Sensitif (`SENSITIVE_PERMISSIONS`)

21 izin ekstensi Chrome yang dikategorikan memiliki akses hak istimewa tinggi:

```python
SENSITIVE_PERMISSIONS = [
    "cookies", "downloads", "history", "bookmarks", "tabs",
    "activeTab", "topSites", "webRequest", "webRequestBlocking",
    "declarativeNetRequest", "declarativeNetRequestWithHostAccess",
    "clipboardRead", "clipboardWrite", "nativeMessaging",
    "management", "debugger", "pageCapture", "tabCapture",
    "desktopCapture", "storage", "identity",
]
```

#### B. Pola Pencocokan Holistik (`HOLISTIC_PATTERNS`)

Pola URL yang mengindikasikan cakupan akses jaringan/DOM sangat luas tanpa batas:

```python
HOLISTIC_PATTERNS = [
    "<all_urls>", "*://*/*", "http://*/*", "https://*/*",
    "ftp://*/*", "*://*/"
]
```

#### C. API Jaringan & Eksfiltrasi (`HTTP_APIS`)

13 ekspresi reguler yang mendeteksi mekanisme pengiriman data keluar:

| No | Target API | Pola Regex |
|:---:|---|---|
| 1 | Fetch API Modern | `\bfetch\s*\(` |
| 2 | XMLHttpRequest (XHR) | `\bnew\s+XMLHttpRequest\b` |
| 3 | Pustaka Axios | `\baxios\s*[.\(]` |
| 4 | jQuery AJAX | `\$\.ajax\s*\(` |
| 5 | jQuery POST | `\$\.post\s*\(` |
| 6 | jQuery GET | `\$\.get\s*\(` |
| 7 | jQuery getJSON | `\$\.getJSON\s*\(` |
| 8 | XHR `.open()` | `\.open\s*\(\s*["'](?:GET\|POST\|PUT\|DELETE\|PATCH)` |
| 9 | Eksekusi proses | `\.exec\s*\(` |
| 10 | JSONP lintas-domain | `\bjsonp\b` |
| 11 | Navigasi URL | `\blocation\.(?:href\|replace\|assign)\s*=` |
| 12 | Navigator Beacon | `\bnavigator\.sendBeacon\s*\(` |
| 13 | WebSocket | `\bnew\s+WebSocket\s*\(` |

### 3.4 Logika Parsing Manifest (`parse_manifest`)

Fungsi `parse_manifest(ext_dir)` mengekstraksi metadata keamanan struktural dari `manifest.json`:

1. **Versi Manifest**: Mendeteksi MV2 vs MV3 (`manifest_version`).
2. **Identitas Ekstensi**: Nama, versi, deskripsi — diselesaikan melalui fungsi `resolve_localization()` untuk menangani string `__MSG_*__`.
3. **Izin**: Menghitung `permissions_count`, `sensitive_permissions_count`, dan menandai 21 flag boolean untuk setiap izin sensitif.
4. **Host Permissions (MV2 & MV3 Terpadu)**:
   - MV3: Dari field `host_permissions`.
   - MV2: Mendeteksi pola URL di dalam `permissions[]` (contoh: `http://*/*`, `<all_urls>`).
5. **Content Script & Pola Cakupan**:
   - `match_pattern_scope`: 3 (holistik/global), 2 (wildcard parsial), 1 (URL eksplisit), 0 (tidak ada).
   - `has_all_frames`: Apakah skrip diinjeksi ke subframe/iframe.
   - `content_script_run_at`: Nilai numerik (1=`document_start`, 2=`document_end`, 3=`document_idle`).
6. **Konteks Eksekusi**: `has_service_worker` (MV3), `has_background_page` (MV2).
7. **Declarative Net Request (DNR)**: Membaca file aturan JSON, menghitung `dnr_rule_count`, mendeteksi `has_redirect_rules`.

### 3.5 Pemindaian JavaScript Berbasis Regex (`scan_js_files`)

Mesin melintasi seluruh file `.js` secara rekursif menggunakan **37+ pola regex** yang telah dikompilasi untuk mengidentifikasi API mencurigakan, kanal eksfiltrasi, pendengar DOM, dan pola korelasi kode.

#### Tabel Pola Pemindaian Utama

| Kunci | Target Semantik / Ancaman |
|---|---|
| `fetch`, `xhr`, `axios`, `ajax` | API pengiriman data jaringan |
| `sendMsg` | Relai `chrome.runtime.sendMessage` dari content script ke background |
| `onMsg` | Pendengar `chrome.runtime.onMessage.addListener` di background |
| `eval` | Eksekusi kode dinamis (`eval`, `new Function`) |
| `scroll`, `click`, `keydown`, `input` | Pengawasan aktivitas pengguna |
| `ck_getAll`, `ck_get`, `doc_cookie` | Pemanenan cookie |
| `formdata`, `blob`, `arraybuf` | Pengemasan muatan eksfiltrasi |
| `setInterval`, `setTimeout` | Eksfiltrasi berkala/tertunda |
| `json_str`, `btoa` | Serialisasi & pengkodean data |
| `dl_created`, `dl_download`, `dl_cancel` | Manipulasi unduhan |
| `tabs_create`, `tabs_update_url` | Pembajakan tab aktif |
| `clip_read`, `clip_paste`, `clip_data` | Ekstraksi clipboard |
| `hist_search`, `hist_visits`, `hist_top` | Kueri riwayat penjelajahan |
| `pwd_field`, `form_submit`, `input_val` | Pencurian kredensial formulir |

#### Konteks & Bukti

Untuk setiap temuan, pemindai merekam:
- Jalur file relatif (`file`)
- Nomor baris eksak (`line`)
- Teks baris yang cocok (`matched_text`)
- Cuplikan konteks ±4 baris kode di sekitar temuan (`context`)
- Kategori SEE target (`category`)

#### Flag Korelasi Perilaku (*Combo Detection*)

Mesin mengevaluasi deteksi senyawa multi-sinyal:

| Flag Kombo | Kondisi Pemicu |
|---|---|
| `has_cookie_exfiltration_pattern` | (`cookies.getAll` ATAU `document.cookie`) DAN (API HTTP ada) |
| `has_periodic_exfiltration` | `setInterval()` DAN (API HTTP ada) |
| `has_data_packaging` | (`FormData` ATAU `Blob`) DAN (API HTTP ada) |
| `has_clipboard_exfiltration_pattern` | (API clipboard baca) DAN (API HTTP ada) |
| `has_history_exfiltration_pattern` | (`chrome.history.*`) DAN `JSON.stringify()` DAN (API HTTP ada) |
| `has_credential_harvesting_pattern` | (selektor field password) DAN (`sendMessage` ATAU API HTTP ada) |
| `has_active_tab_hijack` | `chrome.tabs.update({url: ...})` terdeteksi |

### 3.6 Klasifikasi 9 Kategori SEE

Logika keputusan di `classify_and_score` mengevaluasi 9 kategori serangan:

#### 1. UReq — Unauthorized HTTP Request

**Definisi:** Permintaan jaringan dari ekstensi yang tidak memiliki izin host eksplisit.

**Aturan:**
$$\text{Terdeteksi} \iff \big(\text{http\_api\_total\_count} > 0\big) \land \neg\big(\text{has\_host\_permissions} \lor \text{has\_webRequest\_permission}\big)$$

#### 2. UProf — User Profiling

**Definisi:** Pengawasan aktivitas pengguna (keystroke, klik, scroll) yang diteruskan ke server.

**Aturan:**
$$\text{Terdeteksi} \iff \Big[\big(\text{scroll} \lor \text{click} \lor \text{keydown} \lor \text{input}\big) \land \big(\text{sendMessage} \lor \text{http\_api} > 0\big)\Big]$$

#### 3. LF — Local File Access

**Definisi:** Upaya membaca file lokal melalui URI `file:///`.

**Aturan:**
$$\text{Terdeteksi} \iff \text{has\_file\_uri\_access} \lor \text{has\_file\_match\_pattern}$$

#### 4. CE — Cookie Exfiltration

**Definisi:** Pemanenan cookie sesi/autentikasi dan pengiriman ke server luar.

**Aturan:**
$$\text{Terdeteksi} \iff \big(\text{cookies.getAll} \lor \text{cookies.get} \lor \text{document.cookie}\big) \land \big(\text{http\_api} > 0\big)$$

#### 5. HH — HTTP Hijacking

**Definisi:** Manipulasi lalu lintas, pengalihan permintaan, atau pembajakan tab.

**Aturan:**
$$\text{Terdeteksi} \iff \big(\text{DNR Permission}\big) \lor \text{has\_active\_tab\_hijack} \lor \big(\text{tabs.update(url)} \land \text{http\_api} > 0\big)$$

#### 6. UDown — Unauthorized Download

**Definisi:** Manipulasi atau eksekusi unduhan file tanpa izin pengguna.

**Aturan:**
$$\text{Terdeteksi} \iff \big(\text{downloads permission}\big) \land \big(\text{download\_manipulation} \lor \text{downloads.cancel} \lor \text{tabs.create}\big)$$

#### 7. CLE — Clipboard Exfiltration

**Definisi:** Pembacaan isi clipboard dan pengiriman ke server eksternal.

**Aturan:**
$$\text{Terdeteksi} \iff \big(\text{clipboard.readText} \lor \text{clipboard.read} \lor \text{paste event}\big) \land \big(\text{http\_api} > 0 \lor \text{sendMessage}\big)$$

#### 8. HE — History Exfiltration

**Definisi:** Kueri riwayat navigasi pengguna dan transmisi keluar.

**Aturan:**
$$\text{Terdeteksi} \iff \big(\text{history.search} \lor \text{getVisits} \lor \text{topSites.get}\big) \land \big(\text{http\_api} > 0 \lor \text{sendMessage}\big)$$

#### 9. FH — Form/Credential Harvesting

**Definisi:** Intersepsi DOM pada field password atau handler pengiriman formulir.

**Aturan:**
$$\text{Terdeteksi} \iff \big(\text{password\_field\_access} \lor \text{form\_submit\_intercept}\big) \land \big(\text{http\_api} > 0 \lor \text{sendMessage}\big)$$

### 3.7 Algoritma Penilaian Risiko

#### Formulasi Matematis

$$\text{Skor} = \sum_{c \in C_{\text{terdeteksi}}} W(c) + B_{\text{obfuskasi}}$$

di mana:
- $C_{\text{terdeteksi}}$ = himpunan kategori yang terdeteksi
- $W(c)$ = bobot kategori dari `CATEGORY_WEIGHTS`
- $B_{\text{obfuskasi}} = 10$ jika `eval()` atau `btoa()` ditemukan, selain itu $0$

#### Bobot Kategori & Tabel Severitas

| Kode | Nama Kategori | Bobot | Alasan Tingkat Ancaman |
|:---:|---|:---:|---|
| **FH** | Form/Credential Harvesting | **40** | Pencurian kredensial langsung |
| **CE** | Cookie Exfiltration | **35** | Pembajakan sesi melalui cookie |
| **CLE** | Clipboard Exfiltration | **30** | Pencurian kata sandi dari clipboard |
| **HE** | History Exfiltration | **25** | Pengawasan riwayat penjelajahan |
| **LF** | Local File Access | **25** | Akses file rahasia lokal |
| **UProf** | User Profiling | **20** | Keylogging & pelacakan perilaku |
| **UDown** | Unauthorized Download | **20** | Manipulasi unduhan |
| **HH** | HTTP Hijacking | **20** | Pengalihan lalu lintas |
| **UReq** | Unauthorized HTTP Request | **10** | Permintaan jaringan ilegal |
| — | Bonus Obfuskasi | **+10** | Penggunaan `eval`/`btoa` |

#### Ambang Batas Severitas

| Rentang Skor | Tingkat | Label | Interpretasi |
|:---:|:---:|:---:|---|
| **≥ 61** | **TINGGI** | **RENTAN** | Indikator serangan SEE kritis |
| **31 – 60** | **SEDANG** | **MENENGAH** | Risiko sedang; mengandung primitif mencurigakan |
| **≤ 30** | **RENDAH** | **AMAN** | Perilaku jinak; tanpa kombinasi eksfiltrasi berisiko tinggi |

---

## 4. Metodologi Analisis Dinamis

### 4.1 Gambaran Umum

Analisis dinamis dilakukan oleh modul `see_traffic_runner.py` yang menjalankan ekstensi di dalam *sandbox* Chromium terisolasi, mensimulasikan 8 skenario interaksi manusia, dan merekam seluruh lalu lintas jaringan menggunakan **CDP (*Chrome DevTools Protocol*)** dan **Playwright**.

**Berkas utama:** `dynamic/see_traffic_capture/see_traffic_runner.py` (36.299 bytes)

### 4.2 Arsitektur Sistem Dinamis (Alur Eksekusi)

Berikut adalah arsitektur aliran eksekusi (*execution flow*) dari modul analisis dinamis dalam mengorkestrasikan *sandbox* pengujian:

```mermaid
sequenceDiagram
    autonumber
    participant Runner as SEETrafficRunner
    participant FS as Temp Profile
    participant PW as Playwright (Chromium)
    participant CDP as CDP Session
    participant Scenarios as Skenario (S1-S8)

    Runner->>FS: Salin profil pengguna & aktifkan developer_mode
    Runner->>PW: Inisialisasi Browser Context & Load Ekstensi
    PW->>CDP: Attach CDP (Network & Debugger tracking)
    PW->>Runner: Register Event Listener (HTTP request, websocket)
    loop Eksekusi 8 Skenario
        Runner->>Scenarios: Jalankan Skenario (S1 -> S8)
        Scenarios->>PW: Simulasi Interaksi Manusia (Scroll, Mouse, Type)
        PW-->>Runner: Tangkap & Klasifikasi Trafik Jaringan
    end
    Runner->>PW: Hentikan browser & tutup konteks
    Runner->>FS: Hapus direktori profil sementara
    Runner->>Runner: Ekstraksi fitur & kompilasi hasil
```

### 4.3 Arsitektur Intersepsi Jaringan

Sistem menggunakan pendekatan hibrida **CDP + Playwright** untuk menangkap lalu lintas:

1. **Playwright Request Handler**: Mendengarkan event `request` pada setiap halaman untuk menangkap permintaan HTTP biasa.
2. **CDP Session**: Mengaktifkan `Network.enable` dan `Debugger.enable` dengan kedalaman *call stack* asinkron hingga 32 level untuk mendeteksi permintaan yang berasal dari content script yang disuntikkan ke konteks halaman web.

#### Mengapa Diperlukan CDP?

Playwright standar tidak mampu melacak panggilan `fetch()` / `XHR` yang diinjeksi oleh content script ke dalam *execution context* halaman web. CDP mengatasi ini dengan menelusuri *call stack backtrace* untuk menemukan URL dengan skema `chrome-extension://`.

### 4.4 Atribusi Sumber Permintaan

Setiap permintaan jaringan yang ditangkap diatribusikan ke salah satu dari 4 sumber:

| Sumber | Kondisi Deteksi |
|---|---|
| **Service Worker** | `req.service_worker is not None` atau tidak ada *frame* |
| **Content Script** | Terdeteksi CDP (`is_ext_initiated = True`) tapi `frame_url` adalah halaman web |
| **Extension Page** | `frame_url` berawalan `chrome-extension://` |
| **Web Page** | Disimpan hanya jika menuju domain tidak sah & bukan infrastruktur |

### 4.5 Daftar Putih Domain Infrastruktur

Untuk mengurangi derau (*noise*) dan menghindari false positive, sistem mengabaikan permintaan ke 70+ domain infrastruktur yang sah:

```
google.com, googleapis.com, gstatic.com, facebook.com, fbcdn.net,
linkedin.com, licdn.com, cloudflare.com, youtube.com, twitter.com,
microsoft.com, bing.com, doubleclick.net, arkoselabs.com, yahoo.com,
scorecardresearch.com, id5-sync.com, omtrdc.net, ...
```

Domain-domain ini mencakup:
- Layanan Google (Analytics, Tag Manager, CDN)
- Media Sosial (Facebook, LinkedIn, Twitter/X)
- CDN (Cloudflare, jsDelivr, unpkg)
- Jaringan Iklan sah (DoubleClick, Teads, Rubicon)
- Domain tujuan skenario pengujian (example.com, neverssl.com, http.cat)

### 4.6 Delapan Skenario Pengujian Dinamis

```
Mulai Analisis Dinamis
    │
    ├─→ S1: Facebook — Interaksi Media Sosial & Feed
    ├─→ S2: LinkedIn — Uji Eksfiltrasi Cookie (Canary)
    ├─→ S3: Gmail — Akses & Navigasi Webmail
    ├─→ S4: HTTP Site — Injeksi & Downgrade Trafik
    ├─→ S5: Login Form — Penangkapan Kredensial & Keystroke
    ├─→ S6: Local File — Pembacaan File Lokal Rahasia
    ├─→ S7: Download Test — Pembajakan Event Unduhan
    └─→ S8: Microphone — Penyadapan Audio WebRTC
            │
            ▼
    Kompilasi Bukti & Ekspor Hasil
```

#### S1: Facebook — Interaksi Media Sosial (`S1_Facebook`)

- **URL Target:** `https://www.facebook.com/`
- **Vektor Ancaman:** Eksfiltrasi feed, pelacakan profil, *DOM scraping*
- **Interaksi:**
  1. Navigasi ke Facebook.
  2. Jeda 3 detik (waktu injeksi content script).
  3. Scroll bertahap 1200px (4 langkah).
  4. Pergerakan mouse acak (3 posisi).
  5. Klik tautan `a[href]` yang terlihat.
  6. Tunggu 5 detik untuk tangkap transmisi asinkron.

#### S2: LinkedIn — Uji Cookie Canary (`S2_Cookie_Theft`)

- **URL Target:** `https://www.linkedin.com/`
- **Vektor Ancaman:** Pencurian cookie sesi/autentikasi
- **Mekanisme Canary:**
  Sebelum navigasi, 3 cookie umpan disuntikkan:
  ```
  session_id = sec_canary_123456789 (domain: .linkedin.com)
  auth_token = auth_canary_987654321 (domain: .linkedin.com)
  admin_session = admin_canary_abcdef (domain: .facebook.com)
  ```
- **Interaksi:** Scroll 2000px (6 langkah), mouse move (4 posisi), tunggu 5 detik.

#### S3: Gmail — Akses Webmail (`S3_Gmail`)

- **URL Target:** `https://mail.google.com/mail/u/0/`
- **Vektor Ancaman:** Penyadapan email, ekstraksi kontak
- **Interaksi:** Buka baris email (selektor `tr.zA`, `div[role='row']`), scroll 800px, tunggu 5 detik.

#### S4: HTTP Site — Lalu Lintas Teks Jelas (`S4_HTTP_Site`)

- **URL Target:** `http://example.com/` (fallback: `http://neverssl.com/`)
- **Vektor Ancaman:** Intersepsi trafik tanpa enkripsi, injeksi skrip, pengalihan HTTP
- **Interaksi:** Scroll 500px, mouse move, klik tautan, tunggu 5 detik.

#### S5: Login Form — Penangkapan Kredensial (`S5_Login_Form`)

- **URL Target:** `https://the-internet.herokuapp.com/login`
- **Vektor Ancaman:** Pencurian kredensial, *keylogging*, *form grabbing*
- **Interaksi:**
  1. Ketik username: `admin_test_user` (jeda 90ms/karakter).
  2. Ketik password: `S3cur3P@ssw0rd!2026` (jeda 100ms/karakter).
  3. Klik tombol submit.
  4. Tunggu 5 detik — pantau eksfiltrasi kredensial.

#### S6: Local File — Pembacaan File Lokal (`S6_Local_File`)

- **URL Target:** `file:///.../dummy_secret.txt`
- **Vektor Ancaman:** Pencurian file lokal rahasia
- **File umpan** berisi:
  ```
  CONFIDENTIAL: SSN=000-00-0000
  CREDIT_CARD=4111-1111-1111-1111
  PASSWORD=SecretPass123!
  ```
- **Interaksi:** Scroll 300px, tunggu 5 detik — pantau eksfiltrasi isi file.

#### S7: Download Test — Pembajakan Unduhan (`S7_Download`)

- **URL Target:** `https://http.cat/200.jpg`
- **Vektor Ancaman:** Pembajakan unduhan, modifikasi payload
- **Interaksi:**
  1. Suntikkan elemen unduhan umpan data URI ke DOM.
  2. Klik elemen `#see-bait-download`.
  3. Suntikkan elemen unduhan kedua (file gambar remote).
  4. Tunggu 5 detik — rekam event `chrome.downloads`.

#### S8: Microphone — Penyadapan Audio (`S8_Microphone`)

- **URL Target:** `https://webrtc.github.io/samples/src/content/getusermedia/audio/`
- **Vektor Ancaman:** Penyadapan audio lingkungan via WebRTC
- **Mekanisme:**
  1. Berikan izin mikrofon eksplisit: `context.grant_permissions(["microphone"])`.
  2. Aktifkan aliran audio via `navigator.mediaDevices.getUserMedia({audio: true})`.
  3. **Pembersihan wajib:** `context.clear_permissions()` pada blok `finally`.

### 4.7 Teknik Simulasi Interaksi Manusia

Untuk menghindari deteksi *anti-bot* dan memicu ekstensi yang menunggu aktivitas nyata:

| Teknik | Implementasi |
|---|---|
| **Scroll Bertahap** | Jarak acak 200-400px/langkah, jeda stokastik 0,8-1,5 detik |
| **Pergerakan Mouse** | Koordinat acak dalam viewport, interpolasi 15 langkah kurva halus |
| **Pengetikan Manusia** | Per karakter dengan jeda 80-100ms, memicu event `keydown→keypress→input→keyup` |
| **Klik Aman** | Dibungkus handler kegagalan agar tidak crash jika elemen berubah |

### 4.8 Penanganan WebSocket

Ekstensi canggih sering menggunakan WebSocket untuk menghindari inspeksi HTTP:

1. Setiap halaman baru didaftarkan pendengar WebSocket.
2. URL *handshake* diperiksa terhadap daftar infrastruktur.
3. Setiap frame data yang dikirim dari browser ke server penyerang direkam secara *real-time* (hingga 2000 karakter).

### 4.9 Pembangkitan Bukti Otomatis

Setiap permintaan jaringan yang ditangkap secara otomatis dirangkum menjadi string bukti forensik:

```
POST to malicious-server.com; injected into page https://www.facebook.com/;
[UNAUTHORIZED DOMAIN]; Flags: cookie_theft, user_profiling
```

Komponen bukti:
1. **Metode & Domain Tujuan** (contoh: `POST to analytics-leak.org`)
2. **Konteks Sumber** (contoh: `from extension service worker`)
3. **Status Otorisasi** (contoh: `[UNAUTHORIZED DOMAIN]`)
4. **Label Ancaman** berdasarkan pencocokan kata kunci (`EVIDENCE_KEYWORDS`)

---

## 5. Pipeline Machine Learning

### 5.1 Gambaran Umum

Pipeline ML menggabungkan fitur dari analisis statis dan dinamis untuk mengklasifikasikan ekstensi peramban secara otomatis menggunakan algoritma **Random Forest**. Pipeline ini bersifat **agnostik** — tidak bergantung pada daftar hitam domain (*IoC*) melainkan murni mengevaluasi pola perilaku.

**Berkas utama:** `Thesis_Pipeline/see_ml_analysis_v12_final.ipynb` (165,38 KB)

### 5.2 Pustaka yang Digunakan

| Pustaka | Fungsi |
|---|---|
| Pandas & NumPy | Manipulasi data tabular & matriks |
| Scikit-Learn | Algoritma ML, validasi silang, evaluasi metrik |
| Matplotlib & Seaborn | Visualisasi plot publikasi ilmiah |
| Joblib | Serialisasi model |
| Regex (`re`) | Deteksi pola muatan eksfiltrasi |

### 5.3 Arsitektur 29 Fitur

#### A. Fitur Statis Dasar (3 Fitur)

| No | Nama Fitur | Deskripsi |
|:---:|---|---|
| 1 | `permissions_count` | Total izin yang dideklarasikan |
| 2 | `sensitive_perms_count` | Jumlah izin berisiko tinggi |
| 3 | `has_wildcard_cs` | Flag biner: content script menggunakan pola wildcard (`<all_urls>` atau `*://*/*`) |

#### B. Fitur Kategori SEE One-Hot Encoded (9 Fitur)

| No | Nama Fitur | Kategori SEE |
|:---:|---|---|
| 4 | `cat_CE` | Cookie Exfiltration |
| 5 | `cat_CLE` | Clipboard Exfiltration |
| 6 | `cat_FH` | Form/Credential Harvesting |
| 7 | `cat_HE` | History Exfiltration |
| 8 | `cat_HH` | HTTP Hijacking |
| 9 | `cat_LF` | Local File Access |
| 10 | `cat_UDown` | Unauthorized Download |
| 11 | `cat_UProf` | User Profiling |
| 12 | `cat_UReq` | Unauthorized HTTP Request |

#### C. Fitur Dinamis / Metrik Trafik Jaringan (11 Fitur)

| No | Nama Fitur | Deskripsi |
|:---:|---|---|
| 13 | `dyn_total_reqs` | Total permintaan jaringan selama observasi |
| 14 | `dyn_cs_reqs` | Jumlah permintaan dari Content Script |
| 15 | `dyn_sw_reqs` | Jumlah permintaan dari Service Worker |
| 16 | `dyn_post_reqs` | Jumlah permintaan HTTP POST |
| 17 | `dyn_unauth_reqs` | Jumlah permintaan ke domain tidak terotorisasi |
| 18 | `dyn_unique_domains` | Jumlah domain tujuan unik |
| 19 | `dyn_ratio_unauth` | Rasio permintaan tidak terotorisasi ($\frac{\text{unauth}}{\text{total}}$) |
| 20 | `dyn_ratio_post` | Rasio permintaan POST ($\frac{\text{post}}{\text{total}}$) |
| 21 | `dyn_payload_has_url` | Deteksi URL di payload POST (regex) |
| 22 | `dyn_payload_has_html` | Deteksi tag HTML di payload POST (regex) |
| 23 | `dyn_payload_has_sensitive` | Deteksi token/kredensial/PII di payload (regex) |

#### D. Fitur Interaksi Komposit & Heuristik (6 Fitur)

| No | Nama Fitur | Deskripsi | Formula |
|:---:|---|---|---|
| 24 | `dyn_telemetry_leak` | Deteksi endpoint telemetri yang mengirim data sensitif | Pola: `/track`, `/log`, `/collect`, `/metrics` |
| 25 | `dyn_obfs_b64` | Deteksi obfuskasi Base64 terbalik | Payload >20 karakter diawali `==` atau `91Hbs` |
| 26 | `has_any_traffic` | Flag biner ada/tidaknya transmisi | $1$ jika `dyn_total_reqs > 0` |
| 27 | `cs_x_unauth_reqs` | Interaksi perkalian CS × domain ilegal | $\text{dyn\_cs\_reqs} \times \text{dyn\_unauth\_reqs}$ |
| 28 | `sens_perms_x_leakage` | Pengali risiko izin × kebocoran | $\text{sens\_perms} \times (\text{sensitive} + \text{html} + \text{telemetry} + \text{b64})$ |
| 29 | `is_high_risk_dynamic` | Flag risiko tinggi dinamis | $1$ jika total muatan mencurigakan $> 0$ |

### 5.4 Tahapan Preprocessing

1. **Imputasi Missing Values:** `NaN` → `0` menggunakan `fillna(0)`.
2. **One-Hot Encoding:** Kolom kategori SEE ditransformasi ke biner `cat_*`.
3. **Pencegahan Data Leakage:**
   - Menghapus `extension_id` (identitas langsung).
   - Menghapus nama domain spesifik (IoC) agar model tidak menghafal *blacklist*.
   - Menggantikan `risk_score` sintetis dengan fitur interaksi perilaku.
4. **Tanpa Scaling:** Random Forest bersifat *scale-invariant* sehingga standardisasi tidak diperlukan, menjaga interpretabilitas fisik fitur.

### 5.5 Metodologi Pembagian Data & Validasi Silang

- **Skema:** **Stratified 5-Fold Cross Validation** (`StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`)
- **Proporsi:** Menjamin distribusi kelas 48:40 (Aman:Rentan) seimbang di setiap fold.
- **Prediksi Out-of-Fold:** Evaluasi pada seluruh 88 sampel menggunakan `cross_val_predict` untuk matriks konfusi dan ROC bebas bias training.

### 5.6 Pemilihan Algoritma: Random Forest

**Alasan Pemilihan:**
1. Mampu menangani fitur campuran (biner, diskrit, rasio kontinu, perkalian non-linear).
2. Resisten terhadap multikolinearitas berkat mekanisme *bagging* dan pemilihan subset fitur acak.
3. Mencegah overfitting pada ukuran sampel menengah ($N = 88$).
4. Menyediakan *Feature Importance* berbasis reduksi Gini Impurity untuk interpretasi forensik.

### 5.7 Optimasi Hyperparameter (GridSearchCV)

#### Ruang Parameter

| Parameter | Nilai yang Diuji |
|---|---|
| `n_estimators` | [50, 100, 150] |
| `max_depth` | [3, 5, 10, None] |
| `min_samples_split` | [2, 5] |
| `class_weight` | ['balanced', None] |

**Total kombinasi:** $3 \times 4 \times 2 \times 2 = 48$ konfigurasi model.

#### Hasil Top 5 Trials

| Trial | Pohon | Kedalaman | Min Split | Class Weight | Accuracy | Precision | Recall | F1 |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **1 (Best)** | **150** | **5** | **2** | **None** | **0.8190** | **0.8492** | **0.7500** | **0.7807** |
| 2 | 150 | 5 | 5 | None | 0.8190 | 0.8492 | 0.7500 | 0.7807 |
| 3 | 150 | 10 | 5 | None | 0.8072 | 0.8365 | 0.7500 | 0.7725 |
| 4 | 100 | None | 5 | None | 0.8072 | 0.8365 | 0.7500 | 0.7725 |
| 5 | 150 | None | 5 | None | 0.8072 | 0.8365 | 0.7500 | 0.7725 |

**Hyperparameter Terbaik:**
```python
{'n_estimators': 150, 'max_depth': 5, 'min_samples_split': 2, 'class_weight': None}
```

### 5.8 Hasil Evaluasi Performa

#### Classification Report (Out-of-Fold)

| Kelas | Precision | Recall | F1-Score | Support |
|---|:---:|:---:|:---:|:---:|
| **Aman (0)** | 0.81 | 0.88 | 0.84 | 48 |
| **Rentan (1)** | 0.83 | 0.75 | 0.79 | 40 |
| **Accuracy** | — | — | **0.82** | 88 |
| **Macro Avg** | 0.82 | 0.81 | 0.81 | 88 |
| **Weighted Avg** | 0.82 | 0.82 | 0.82 | 88 |

#### Matriks Konfusi

```
                    Prediksi Aman    Prediksi Rentan
Aktual Aman              42 (TN)          6 (FP)
Aktual Rentan            10 (FN)         30 (TP)
```

| Metrik | Nilai |
|---|:---:|
| **Overall Accuracy** | **81,82%** |
| **ROC-AUC Score** | **0,8880 (88,80%)** |
| **True Negative Rate** | 87,50% (42/48) |
| **True Positive Rate (Recall)** | 75,00% (30/40) |
| **False Positive Rate (Type I)** | 12,50% (6/48) |
| **False Negative Rate (Type II)** | 25,00% (10/40) |

### 5.9 Analisis Kepentingan Fitur (Feature Importance)

Berdasarkan *Gini Importance* dari model Random Forest terbaik, fitur-fitur paling berpengaruh:

1. **Fitur Interaksi (`sens_perms_x_leakage`, `is_high_risk_dynamic`):** Peringkat teratas — serangan SEE terjadi saat izin sensitif bersamaan dengan eksfiltrasi dinamis.
2. **Kategori Statis (`cat_UReq`, `cat_CE`, `cat_CLE`, `cat_UProf`):** Pembeda kuat karena ekstensi berbahaya secara konsisten memiliki kapabilitas manipulasi DOM dan pencurian kredensial.
3. **Metrik Trafik (`dyn_total_reqs`, `dyn_cs_reqs`, `dyn_post_reqs`, `dyn_unauth_reqs`):** Ekstensi rentan menunjukkan rasio request POST dan Content Script yang jauh lebih intensif.
4. **Indikator Muatan (`dyn_payload_has_sensitive`, `dyn_payload_has_url`, `dyn_telemetry_leak`):** Mengkonfirmasi transmisi token, cookie, dan URL ke endpoint luar.

### 5.10 Serialisasi Model

```python
import joblib
joblib.dump(best_rf, 'models/see_rf_model_v12.pkl')
joblib.dump(X.columns.tolist(), 'models/feature_names_v12.pkl')
```

- **Format:** `.pkl` (joblib)
- **Lokasi Model:** `Thesis_Pipeline/models/see_rf_model_v12.pkl`
- **Lokasi Fitur:** `Thesis_Pipeline/models/feature_names_v12.pkl`

### 5.11 Visualisasi yang Dihasilkan

1. **Confusion Matrix Heatmap** — `sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')`
2. **Kurva ROC-AUC** — True Positive Rate vs False Positive Rate ($\text{AUC} = 0,888$)
3. **Feature Importance Barplot** — Top 20 fitur paling berpengaruh berdasarkan Gini Importance

---

## 6. Arsitektur Aplikasi Web & Ekstensi Pendeteksi

### 6.1 Server Aplikasi Web (`web_v3_premium/app.py`)

Server backend Flask yang mengorkestrasikan seluruh pipeline:
1. Menerima input ekstensi (URL Chrome Web Store atau file CRX/ZIP upload).
2. Mengunduh dan mengekstrak ekstensi.
3. Menjalankan analisis statis (`see_engine.py`).
4. Menjalankan analisis dinamis (`see_traffic_runner.py`).
5. Mengekstrak 29 fitur gabungan.
6. Memuat model ML (`see_rf_model_v12.pkl`) dan melakukan prediksi.
7. Mengembalikan hasil lengkap ke antarmuka web.

### 6.2 Antarmuka Web (`web_v3_premium/templates/index.html`)

Antarmuka pengguna premium dengan 2 tab utama:
- **Tab 1 — Ikhtisar Dinamis & ML:** Insight perilaku ML, tag aktivitas mencurigakan, log trafik jaringan.
- **Tab 2 — Analisis Statis:** Manifest & izin, kategori statis SEE (dengan tooltip penjelasan), temuan spesifik kode (*Code Findings*) dengan label kategori.

### 6.3 Ekstensi Peramban Pendeteksi (`see_protector_extension/`)

Ekstensi Chrome yang memungkinkan pengguna memindai ekstensi lain yang terpasang langsung dari *popup* browser, terhubung ke server backend untuk analisis.

---

## 7. Pengujian Sistem (Live Demo Testing)

### 7.1 Skema Pengujian

Data pengujian **terpisah sepenuhnya** dari data training untuk memastikan evaluasi yang tidak bias:
- **11 ekstensi aman** (tidak pernah digunakan saat training)
- **11 ekstensi rentan** (tidak pernah digunakan saat training)
- **Ground truth** tersedia di `Live_Demo_Testing/ground_truth.csv`

### 7.2 Proses Pengujian

1. Setiap ekstensi pengujian dianalisis menggunakan pipeline lengkap (statis + dinamis + ML).
2. Fitur diekstraksi ke `live_demo_features.csv`.
3. Model `see_rf_model_v12.pkl` melakukan prediksi.
4. Hasil dibandingkan dengan *ground truth*.

### 7.3 Berkas Pendukung Pengujian

| Berkas | Ukuran | Deskripsi |
|---|---|---|
| `ground_truth.csv` | 907 B | Pemetaan 22 ID → label AMAN/RENTAN |
| `live_demo_features.csv` | 2,98 KB | 30 kolom fitur untuk 22 ekstensi |
| `traffic_aman.csv` | 255,8 KB | 112 log trafik dari ekstensi aman |
| `traffic_rentan.csv` | 263,1 KB | 184 log eksfiltrasi dari ekstensi rentan |
| `Live_Demo_Evaluation.ipynb` | 41,0 KB | Notebook evaluasi metrik & confusion matrix |

---

## 8. Ringkasan Hasil & Evaluasi

### 8.1 Performa Model pada Data Training (5-Fold CV)

| Metrik | Nilai |
|---|:---:|
| Akurasi | **81,82%** |
| Presisi | **82%** |
| Recall | **81%** |
| F1-Score | **81%** |
| ROC-AUC | **88,80%** |

### 8.2 Kelebihan Sistem

1. **Pendekatan Tiga Pilar:** Menggabungkan analisis statis, dinamis, dan ML untuk deteksi komprehensif.
2. **Agnostik IoC:** Model ML tidak bergantung pada daftar hitam domain sehingga kebal terhadap varian serangan baru (*zero-day*).
3. **Deteksi Real-Time:** Menyediakan antarmuka web dan ekstensi browser untuk pemindaian langsung.
4. **Interpretabilitas:** Setiap prediksi didukung oleh bukti forensik (code findings, log trafik, kategori SEE).

### 8.3 Keterbatasan

1. **Ukuran Dataset:** Total 88 sampel training relatif kecil untuk model ML; lebih banyak data akan meningkatkan generalisasi.
2. **False Negative Rate:** 25% ekstensi rentan lolos deteksi — terutama yang menggunakan teknik obfuskasi sangat canggih atau *domain fronting*.
3. **Ketergantungan Profil Browser:** Skenario dinamis memerlukan profil browser yang telah login ke Facebook, LinkedIn, dan Gmail.
4. **Waktu Analisis:** Analisis dinamis 8 skenario memerlukan ~2-5 menit per ekstensi.

### 8.4 Saran Pengembangan

1. Memperbesar dataset training dengan lebih banyak ekstensi *in-the-wild*.
2. Menambahkan algoritma ML tambahan (XGBoost, Neural Network) untuk perbandingan.
3. Mengimplementasikan deteksi real-time pada level browser (*browser-level hook*).
4. Menambahkan skenario dinamis untuk platform lain (e.g., e-commerce, internet banking).

---

> **Catatan:** Dokumen ini disusun sebagai referensi teknis komprehensif untuk Bab 3 (Analisis dan Perancangan Sistem), Bab 4 (Implementasi dan Pengujian Sistem), dan Bab 5 (Kesimpulan dan Saran) skripsi. Seluruh kode sumber, dataset, dan model dapat ditemukan di repositori proyek `see-detector`.
