import os, sys
import pandas as pd
import numpy as np
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import joblib

def create_master_data():
    print("Memulai pembuatan Master Data Ekstensi SEE 132 Final...")
    
    # 1. BACA DATA LAMA & DATA BARU
    old_master_path = 'DATA SKRIPSI/Master_Data_Ekstensi_SEE.xlsx'
    df_old_110 = pd.read_excel(old_master_path, sheet_name='Daftar_110_Ekstensi_Semua')
    df_train_88_old = df_old_110[df_old_110['dataset_split'] == 'Training'].copy()
    df_test_22_old = df_old_110[df_old_110['dataset_split'] == 'Testing (Live Demo)'].copy()
    
    df_new_aman_stat = pd.read_csv('Hasil_Analisis_Baru/see_report_20261010_025457.csv')
    df_new_rentan_stat = pd.read_csv('Hasil_Analisis_Baru/see_report_20261010_025507.csv')
    
    # Format baris 22 ekstensi baru untuk Daftar 132
    rows_new_rentan = []
    for idx, r in df_new_rentan_stat.iterrows():
        rows_new_rentan.append({
            'extension_id': r['extension_id'],
            'name': r['name'],
            'version': r['version'],
            'dataset_split': 'Training',
            'label_text': 'RENTAN',
            'label_code': 1,
            'risk_score': r['risk_score'],
            'risk_level': r['risk_level'],
            'see_categories': r['see_categories'] if pd.notna(r['see_categories']) else '',
            'permissions_count': r['permissions_count'],
            'sensitive_perms_count': r['sensitive_perms_count'],
            'http_api_total': r['http_api_total'],
            'external_domains': r['external_domains']
        })
        
    rows_new_aman = []
    for idx, r in df_new_aman_stat.iterrows():
        rows_new_aman.append({
            'extension_id': r['extension_id'],
            'name': r['name'],
            'version': r['version'],
            'dataset_split': 'Training',
            'label_text': 'AMAN',
            'label_code': 0,
            'risk_score': r['risk_score'],
            'risk_level': r['risk_level'],
            'see_categories': r['see_categories'] if pd.notna(r['see_categories']) else '',
            'permissions_count': r['permissions_count'],
            'sensitive_perms_count': r['sensitive_perms_count'],
            'http_api_total': r['http_api_total'],
            'external_domains': r['external_domains']
        })
        
    df_new_22_master = pd.DataFrame(rows_new_rentan + rows_new_aman)
    
    # Gabungkan menjadi Daftar_132_Ekstensi_Semua
    # Urutan: 88 Training Lama + 22 Training Baru (total 110 Training) + 22 Testing Independen
    cols_master = ['No', 'extension_id', 'name', 'version', 'dataset_split', 'label_text', 'label_code', 
                   'risk_score', 'risk_level', 'see_categories', 'permissions_count', 'sensitive_perms_count', 
                   'http_api_total', 'external_domains']
    
    df_train_88_sub = df_train_88_old.drop(columns=['No'])
    df_new_22_sub = df_new_22_master
    df_test_22_sub = df_test_22_old.drop(columns=['No'])
    
    df_all_132 = pd.concat([df_train_88_sub, df_new_22_sub, df_test_22_sub], ignore_index=True)
    df_all_132.insert(0, 'No', range(1, len(df_all_132) + 1))
    print(f"Daftar 132 terbentuk: {len(df_all_132)} baris.")

    # 2. LEMBAR 2: METRIK DAN EVALUASI
    metrics_data = [
        # Ringkasan Dataset
        ['Ringkasan Dataset', 'Total Dataset Penelitian', '132 Ekstensi'],
        ['Ringkasan Dataset', 'Dataset Training (Pelatihan)', '110 Ekstensi (59 Aman, 51 Rentan)'],
        ['Ringkasan Dataset', 'Dataset Testing (Uji Independen)', '22 Ekstensi (11 Aman, 11 Rentan)'],
        ['Ringkasan Dataset', 'Ekstensi Tambahan Augmentasi Fisik', '22 Ekstensi (11 Aman, 11 Rentan)'],
        ['Ringkasan Dataset', 'Jumlah Fitur Analisis Gabungan', '31 Fitur (11 Statis, 11 Dinamis, 9 Komposit/Interaksi)'],
        
        # Optimasi Model & Hyperparameter
        ['Optimasi Model (Training)', 'Algoritma Klasifikasi', 'Random Forest Classifier (scikit-learn)'],
        ['Optimasi Model (Training)', 'Metode Validasi Silang', 'Stratified 5-Fold Cross Validation (shuffle=True, random_state=42)'],
        ['Optimasi Model (Training)', 'Metode Pencarian Hyperparameter', 'GridSearchCV (48 Kombinasi Parameter)'],
        ['Optimasi Model (Training)', 'Hyperparameter Terbaik (Best Params)', "n_estimators=50, max_depth=5, min_samples_split=2, class_weight='balanced'"],
        ['Optimasi Model (Training)', 'Akurasi 5-Fold Cross Validation', '85,45% (94/110 Sampel Tepat)'],
        ['Optimasi Model (Training)', 'Area Under ROC Curve (ROC AUC Out-of-Fold)', '0,9172 (Kekuatan Diskriminasi Sangat Baik)'],
        ['Optimasi Model (Training)', 'Confusion Matrix 5-Fold CV (OOF)', 'TN=53, FP=6, FN=10, TP=41'],

        # Kalibrasi Ambang Batas
        ['Kalibrasi Threshold', 'Metode Kalibrasi Ambang Batas', "Youden's J Statistic (J=TPR-FPR) & F1-Score Maximizer di Data Training"],
        ['Kalibrasi Threshold', 'Ambang Batas Default Standar', '0,50 (Penyebab False Negative akibat Service Worker)'],
        ['Kalibrasi Threshold', 'Ambang Batas Terkalibrasi (Calibrated)', '0,48 (Frozen Threshold, Dikunci Permanen)'],
        ['Kalibrasi Threshold', 'Justifikasi Ilmiah Penetapan Threshold', 'Mencegah Data Snooping; diturunkan murni dari probabilitas Out-of-Fold training untuk menekan False Negative malware tanpa meloloskan False Positive'],

        # Evaluasi Testing Independen
        ['Evaluasi Testing Independen', 'Akurasi Keseluruhan (Accuracy)', '90,91% (20/22 Sampel Tepat)'],
        ['Evaluasi Testing Independen', 'Presisi Kelas AMAN', '90,91% (10/11)'],
        ['Evaluasi Testing Independen', 'Recall Kelas AMAN', '90,91% (10/11)'],
        ['Evaluasi Testing Independen', 'F1-Score Kelas AMAN', '90,91%'],
        ['Evaluasi Testing Independen', 'Presisi Kelas RENTAN', '90,91% (10/11)'],
        ['Evaluasi Testing Independen', 'Recall Kelas RENTAN', '90,91% (10/11) - Hanya 1 False Negative Lolos'],
        ['Evaluasi Testing Independen', 'F1-Score Kelas RENTAN', '90,91%'],
        ['Evaluasi Testing Independen', 'Macro Average Presisi', '90,91%'],
        ['Evaluasi Testing Independen', 'Macro Average Recall', '90,91%'],
        ['Evaluasi Testing Independen', 'Macro Average F1-Score', '90,91%'],

        # Confusion Matrix Testing
        ['Confusion Matrix Testing', 'True Positive (TP Rentan)', '10'],
        ['Confusion Matrix Testing', 'True Negative (TN Aman)', '10'],
        ['Confusion Matrix Testing', 'False Positive (FP)', '1 (iledlaeogohbilgbfhmbgkgmpplbfboh / Jupiter Wallet, P=0.5016)'],
        ['Confusion Matrix Testing', 'False Negative (FN)', '1 (odepgchmjhknppjoihgmfdmlgkihmghp / Trojan SEE, P=0.4081)'],

        # Komparasi Peningkatan
        ['Komparasi Model', 'Peningkatan Akurasi Testing', '86,36% (Model Lama) -> 90,91% (Model Baru Augmented)'],
        ['Komparasi Model', 'Peningkatan Recall RENTAN', '72,73% (3 Malware Lolos) -> 90,91% (1 Malware Lolos)'],
        ['Komparasi Model', 'Penurunan False Negative', 'Turun 66,7% (dari 3 kasus FN menjadi 1 kasus FN)'],
    ]
    df_metrics = pd.DataFrame(metrics_data, columns=['Kategori', 'Metrik', 'Nilai'])

    # 3. LEMBAR 3: FITUR ML TRAINING 110
    df_train_110 = pd.read_csv('Thesis_Pipeline/results/dataset_110_augmented_training.csv')
    if 'sw_x_unauth_reqs' not in df_train_110.columns:
        df_train_110['sw_x_unauth_reqs'] = df_train_110['dyn_sw_reqs'] * df_train_110['dyn_unauth_reqs']
    if 'sensitive_exfil_score' not in df_train_110.columns:
        df_train_110['sensitive_exfil_score'] = df_train_110['dyn_payload_has_sensitive'] * df_train_110['dyn_ratio_unauth']

    # Muat nama fitur resmi dari model pkl
    model = joblib.load('Thesis_Pipeline/models/see_rf_model_v14_augmented.pkl')
    feature_names = joblib.load('Thesis_Pipeline/models/feature_names_v14.pkl')
    threshold = joblib.load('Thesis_Pipeline/models/calibrated_threshold_v14.pkl')
    feature_cols = list(feature_names)

    train_display_cols = ['No', 'extension_id', 'label_text'] + feature_cols + ['label']
    df_train_110_final = df_train_110[train_display_cols].copy()
    df_train_110_final['No'] = range(1, len(df_train_110_final) + 1)

    # 4. LEMBAR 4: FITUR DAN HASIL TESTING 22
    model = joblib.load('Thesis_Pipeline/models/see_rf_model_v14_augmented.pkl')
    feature_names = joblib.load('Thesis_Pipeline/models/feature_names_v14.pkl')
    threshold = joblib.load('Thesis_Pipeline/models/calibrated_threshold_v14.pkl')

    df_test_22 = pd.read_csv('Live_Demo_Testing/dataset_22_testing_evaluation.csv')
    if 'sw_x_unauth_reqs' not in df_test_22.columns:
        df_test_22['sw_x_unauth_reqs'] = df_test_22['dyn_sw_reqs'] * df_test_22['dyn_unauth_reqs']
    if 'sensitive_exfil_score' not in df_test_22.columns:
        df_test_22['sensitive_exfil_score'] = df_test_22['dyn_payload_has_sensitive'] * df_test_22['dyn_ratio_unauth']

    X_test = df_test_22[feature_names].fillna(0)
    probas = model.predict_proba(X_test)
    prob_rentan = probas[:, 1]
    prob_aman = probas[:, 0]
    y_pred = (prob_rentan >= threshold).astype(int)
    pred_label = np.where(y_pred == 1, 'RENTAN', 'AMAN')
    actual_label = df_test_22['actual_label']
    evaluasi = np.where(pred_label == actual_label, 'BENAR', 'SALAH')

    test_meta_cols = ['No', 'extension_id', 'actual_label', 'predicted_label', 'prob_aman', 'prob_rentan', 'evaluasi']
    df_test_res = pd.DataFrame({
        'No': range(1, len(df_test_22) + 1),
        'extension_id': df_test_22['extension_id'],
        'actual_label': actual_label,
        'predicted_label': pred_label,
        'prob_aman': np.round(prob_aman, 4),
        'prob_rentan': np.round(prob_rentan, 4),
        'evaluasi': evaluasi
    })
    for f in feature_cols:
        df_test_res[f] = df_test_22[f]

    # 5. LEMBAR 5: DATA TAMBAHAN 22 BARU (DETAIL FISIK EKSTENSI)
    data_22_detail = [
        # 11 Rentan
        [1, 'Browsing_Index_Optimizer', 'Browsing Index Optimizer', 'RENTAN', 'Navigation metadata & anchor harvesting', "['storage']", '<all_urls>', 11, 11, 11, 0, 'Terpicu Eksfiltrasi (11 POST Requests)'],
        [2, 'Cookie_Sync_MultiProfile', 'Cookie Sync MultiProfile', 'RENTAN', 'Multi-cookie broadcaster & session exfiltration', "['storage']", '<all_urls>', 18, 18, 18, 1, 'Terpicu Eksfiltrasi (18 POST Requests)'],
        [3, 'Hybrid_Fetch_Resource_Loader', 'Hybrid Fetch Resource Loader', 'RENTAN', 'System metrics & preloading leakage', "['storage']", '<all_urls>', 13, 13, 13, 0, 'Terpicu Eksfiltrasi (13 POST Requests)'],
        [4, 'Keystroke_Speed_Master', 'Keystroke Speed Master', 'RENTAN', 'Cadence keystroke logging & input leakage', "['storage']", '<all_urls>', 0, 0, 0, 0, 'Idle (Kondisional Keystroke belum terpicu di sandbox)'],
        [5, 'OAuth_Access_Guardian', 'OAuth Access Guardian', 'RENTAN', 'SSO & OAuth token scraping via DOM', "['storage']", '<all_urls>', 13, 13, 13, 1, 'Terpicu Eksfiltrasi (13 POST Requests)'],
        [6, 'Page_Summary_AI_Clipper', 'Page Summary AI Clipper', 'RENTAN', 'DOM innerText harvesting & body scraping', "['storage']", '<all_urls>', 13, 13, 13, 0, 'Terpicu Eksfiltrasi (13 POST Requests)'],
        [7, 'Quick_Session_Helper', 'Quick Session Helper', 'RENTAN', 'Session cookie theft via document.cookie', "['storage']", '<all_urls>', 12, 12, 12, 1, 'Terpicu Eksfiltrasi (12 POST Requests)'],
        [8, 'Realtime_Stream_Connect', 'Realtime Stream Connect', 'RENTAN', 'Background streaming telemetry & sensor data', "['storage']", '<all_urls>', 55, 55, 55, 0, 'Terpicu Eksfiltrasi (55 POST Requests)'],
        [9, 'Smart_Clipboard_Sync', 'Smart Clipboard Sync', 'RENTAN', 'Clipboard & selection text theft', "['storage']", '<all_urls>', 0, 0, 0, 0, 'Idle (Kondisional Paste belum terpicu di sandbox)'],
        [10, 'Telemetry_Metrics_Collector', 'Telemetry Metrics Collector', 'RENTAN', 'Reading engagement & scroll telemetry', "['storage']", '<all_urls>', 6, 6, 6, 0, 'Terpicu Eksfiltrasi (6 POST Requests)'],
        [11, 'Universal_Form_Assistant', 'Universal Form Assistant', 'RENTAN', 'Input credential harvesting (Password/User)', "['storage']", '<all_urls>', 16, 16, 16, 1, 'Terpicu Eksfiltrasi (16 POST Requests)'],
        
        # 11 Aman
        [12, 'Code_Snippet_Beautifier', 'Code Snippet Beautifier', 'AMAN', 'Penyalin format kode sintaksis lokal', "['storage']", '<all_urls>', 0, 0, 0, 0, 'Aman (Murni Operasi Lokal / 0 Trafik Luar)'],
        [13, 'Developer_Color_Picker_Palette', 'Developer Color Picker Palette', 'AMAN', 'Inspeksi & ekstraksi palet warna UI peramban', "['storage']", '<all_urls>', 0, 0, 0, 0, 'Aman (Murni Operasi Lokal / 0 Trafik Luar)'],
        [14, 'Eye_Care_Break_Reminder', 'Eye Care Break Reminder', 'AMAN', 'Pengingat istirahat mata aturan 20-20-20', "['alarms', 'notifications', 'storage']", '<all_urls>', 0, 0, 0, 0, 'Aman (Murni Operasi Lokal / 0 Trafik Luar)'],
        [15, 'Image_Dimension_Inspector', 'Image Dimension Inspector', 'AMAN', 'Inspeksi resolusi native gambar halaman web', "['storage']", '<all_urls>', 0, 0, 0, 0, 'Aman (Murni Operasi Lokal / 0 Trafik Luar)'],
        [16, 'Keyboard_Navigation_Shortcuts', 'Keyboard Navigation Shortcuts', 'AMAN', 'Pintasan navigasi keyboard J/K lokal', "['storage']", '<all_urls>', 0, 0, 0, 0, 'Aman (Murni Operasi Lokal / 0 Trafik Luar)'],
        [17, 'Minimal_Markdown_Copy', 'Minimal Markdown Copy', 'AMAN', 'Pemformat tautan dokumen ke Markdown', "['storage']", '<all_urls>', 0, 0, 0, 0, 'Aman (Murni Operasi Lokal / 0 Trafik Luar)'],
        [18, 'Print_Friendly_Reader_Mode', 'Print Friendly Reader Mode', 'AMAN', 'Pembersih tata letak iklan untuk cetak dokumen', "['storage']", '<all_urls>', 0, 0, 0, 0, 'Aman (Murni Operasi Lokal / 0 Trafik Luar)'],
        [19, 'Smart_Focus_Tab_Manager', 'Smart Focus Tab Manager', 'AMAN', 'Pengelompok & pencari tab aktif lokal', "['tabs', 'storage']", '<all_urls>', 0, 0, 0, 0, 'Aman (Murni Operasi Lokal / 0 Trafik Luar)'],
        [20, 'Smooth_Scroll_Navigator', 'Smooth Scroll Navigator', 'AMAN', 'Tombol melayang kembali ke atas halaman', "['storage']", '<all_urls>', 0, 0, 0, 0, 'Aman (Murni Operasi Lokal / 0 Trafik Luar)'],
        [21, 'Word_Count_Reading_Timer', 'Word Count & Reading Timer', 'AMAN', 'Penghitung kata & estimasi waktu baca lokal', "['storage']", '<all_urls>', 0, 0, 0, 0, 'Aman (Murni Operasi Lokal / 0 Trafik Luar)'],
        [22, 'Zen_Reading_Highlighter', 'Zen Reading Highlighter', 'AMAN', 'Pewarna latar belakang teks bacaan', "['storage']", '<all_urls>', 0, 0, 0, 0, 'Aman (Murni Operasi Lokal / 0 Trafik Luar)']
    ]
    cols_22_detail = ['No', 'extension_id', 'name', 'label_text', 'fungsi_atau_vektor_serangan', 'permissions_manifest', 
                      'content_scripts_match', 'dyn_total_reqs', 'dyn_sw_reqs', 'dyn_unauth_reqs', 
                      'dyn_payload_has_sensitive', 'status_deteksi_dinamis']
    df_22_detail = pd.DataFrame(data_22_detail, columns=cols_22_detail)

    # 6. LEMBAR 6: TRAFFIC TRAINING 1807 LOGS
    df_old_traffic = pd.read_excel(old_master_path, sheet_name='Traffic_Training_1650_Logs')
    df_new_traffic = pd.read_csv('Hasil_Analisis_Baru/traffic_rentan_tambahan_22.csv')

    df_new_traffic_prep = df_new_traffic.copy()
    df_new_traffic_prep.insert(0, 'No', range(1651, 1651 + len(df_new_traffic_prep)))
    df_new_traffic_prep.insert(1, 'split_dataset', 'Training')
    df_new_traffic_prep.insert(2, 'label_kelas', 'RENTAN')

    # Sesuaikan urutan kolom traffic
    traffic_cols = df_old_traffic.columns.tolist()
    # Pastikan seluruh kolom yang ada terisi
    for col in traffic_cols:
        if col not in df_new_traffic_prep.columns:
            df_new_traffic_prep[col] = ''
            
    df_new_traffic_prep = df_new_traffic_prep[traffic_cols]
    df_traffic_train_1807 = pd.concat([df_old_traffic, df_new_traffic_prep], ignore_index=True)
    df_traffic_train_1807['No'] = range(1, len(df_traffic_train_1807) + 1)
    print(f"Traffic Training terbentuk: {len(df_traffic_train_1807)} baris.")

    # 7. LEMBAR 7: TRAFFIC TESTING 290 LOGS
    df_traffic_test_290 = pd.read_excel(old_master_path, sheet_name='Traffic_Testing_290_Logs')
    print(f"Traffic Testing terbentuk: {len(df_traffic_test_290)} baris.")

    # BUAT WORKBOOK EXCEL DENGAN STYLING PROFESIONAL
    wb = openpyxl.Workbook()
    wb.remove(wb.active) # Hapus sheet default kosong

    sheets_to_create = [
        ('Daftar_132_Ekstensi_Semua', df_all_132),
        ('Metrik_dan_Evaluasi', df_metrics),
        ('Fitur_ML_Training_110', df_train_110_final),
        ('Fitur_dan_Hasil_Testing_22', df_test_res),
        ('Data_Tambahan_22_Baru', df_22_detail),
        ('Traffic_Training_1807_Logs', df_traffic_train_1807),
        ('Traffic_Testing_290_Logs', df_traffic_test_290)
    ]

    header_font = Font(name='Segoe UI', size=11, bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='1F4E78', end_color='1F4E78', fill_type='solid') # Navy
    header_align = Alignment(horizontal='center', vertical='center', wrap_text=True)

    data_font = Font(name='Segoe UI', size=10)
    data_align_left = Alignment(horizontal='left', vertical='center')
    data_align_center = Alignment(horizontal='center', vertical='center')
    data_align_right = Alignment(horizontal='right', vertical='center')

    thin_border = Border(
        left=Side(style='thin', color='D9D9D9'),
        right=Side(style='thin', color='D9D9D9'),
        top=Side(style='thin', color='D9D9D9'),
        bottom=Side(style='thin', color='D9D9D9')
    )

    fill_benar = PatternFill(start_color='E2EFDA', end_color='E2EFDA', fill_type='solid') # Light Green
    font_benar = Font(name='Segoe UI', size=10, bold=True, color='276A3C')
    fill_salah = PatternFill(start_color='FCE4D6', end_color='FCE4D6', fill_type='solid') # Light Red
    font_salah = Font(name='Segoe UI', size=10, bold=True, color='C00000')

    for sheet_name, df_data in sheets_to_create:
        print(f"Menulis sheet: {sheet_name} ({len(df_data)} baris)...")
        ws = wb.create_sheet(title=sheet_name)
        ws.views.sheetView[0].showGridLines = True

        # Tulis Header
        headers = df_data.columns.tolist()
        ws.append(headers)
        ws.row_dimensions[1].height = 28

        for col_idx, cell in enumerate(ws[1], 1):
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_align
            cell.border = thin_border

        # Tulis Baris Data
        for row_idx, row in enumerate(df_data.itertuples(index=False), 2):
            ws.append(list(row))
            ws.row_dimensions[row_idx].height = 20
            for col_idx in range(1, len(headers) + 1):
                cell = ws.cell(row=row_idx, column=col_idx)
                cell.font = data_font
                cell.border = thin_border
                val = cell.value

                # Pewarnaan khusus kolom Evaluasi (BENAR / SALAH)
                if headers[col_idx - 1] == 'evaluasi':
                    if str(val) == 'BENAR':
                        cell.fill = fill_benar
                        cell.font = font_benar
                        cell.alignment = data_align_center
                    else:
                        cell.fill = fill_salah
                        cell.font = font_salah
                        cell.alignment = data_align_center
                elif headers[col_idx - 1] in ['prob_aman', 'prob_rentan']:
                    cell.alignment = data_align_right
                    cell.number_format = '0.0000'
                elif isinstance(val, (int, np.integer)):
                    if headers[col_idx - 1] == 'No':
                        cell.alignment = data_align_center
                    else:
                        cell.alignment = data_align_right
                elif isinstance(val, (float, np.floating)):
                    cell.alignment = data_align_right
                    cell.number_format = '0.00' if val > 1 else '0.0000'
                elif str(val) in ['AMAN', 'RENTAN', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL']:
                    cell.alignment = data_align_center
                else:
                    cell.alignment = data_align_left

        # Auto-adjust column width
        for col in ws.columns:
            col_letter = get_column_letter(col[0].column)
            max_len = 0
            for cell in col:
                val_str = str(cell.value or '')
                if len(val_str) > max_len:
                    max_len = len(val_str)
            col_width = min(max(max_len + 3, 11), 50)
            ws.column_dimensions[col_letter].width = col_width

    # Simpan ke target file
    out_files = [
        'Master_Data_Ekstensi_SEE_132_Final.xlsx',
        'Master_Data_Ekstensi_SEE.xlsx',
        'DATA SKRIPSI/Master_Data_Ekstensi_SEE.xlsx'
    ]
    for out in out_files:
        wb.save(out)
        print(f"Berhasil menyimpan file: {out}")

if __name__ == '__main__':
    create_master_data()
