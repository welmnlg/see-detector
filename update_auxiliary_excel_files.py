import openpyxl
import pandas as pd
import numpy as np
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def update_auxiliary():
    print("Mengupdate file pendukung di DATA SKRIPSI...")
    
    # Baca dari Master Data baru
    master_path = 'Master_Data_Ekstensi_SEE_132_Final.xlsx'
    wb_master = openpyxl.load_workbook(master_path, data_only=True)
    
    # 1. Update Data_Training_SEE.xlsx
    # Sheets: ['Daftar_Ekstensi_Training', 'Fitur_ML_Training_110', 'Traffic_Network_Training']
    df_all = pd.read_excel(master_path, sheet_name='Daftar_132_Ekstensi_Semua')
    df_train_list = df_all[df_all['dataset_split'] == 'Training'].copy()
    df_train_feat = pd.read_excel(master_path, sheet_name='Fitur_ML_Training_110')
    df_train_traffic = pd.read_excel(master_path, sheet_name='Traffic_Training_1807_Logs')
    
    wb_train = openpyxl.Workbook()
    wb_train.remove(wb_train.active)
    
    # Styles
    h_font = Font(name='Segoe UI', size=11, bold=True, color='FFFFFF')
    h_fill = PatternFill(start_color='1F4E78', end_color='1F4E78', fill_type='solid')
    h_align = Alignment(horizontal='center', vertical='center')
    d_font = Font(name='Segoe UI', size=10)
    border = Border(left=Side(style='thin', color='D9D9D9'), right=Side(style='thin', color='D9D9D9'),
                    top=Side(style='thin', color='D9D9D9'), bottom=Side(style='thin', color='D9D9D9'))

    for title, df in [('Daftar_Ekstensi_Training', df_train_list),
                      ('Fitur_ML_Training_110', df_train_feat),
                      ('Traffic_Network_Training', df_train_traffic)]:
        ws = wb_train.create_sheet(title=title)
        ws.views.sheetView[0].showGridLines = True
        ws.append(df.columns.tolist())
        ws.row_dimensions[1].height = 26
        for c in ws[1]:
            c.font = h_font
            c.fill = h_fill
            c.alignment = h_align
            c.border = border
        for r_idx, r in enumerate(df.itertuples(index=False), 2):
            ws.append(list(r))
            for col_idx in range(1, len(df.columns) + 1):
                c = ws.cell(row=r_idx, column=col_idx)
                c.font = d_font
                c.border = border
        for col in ws.columns:
            l = get_column_letter(col[0].column)
            m = max(len(str(c.value or '')) for c in col)
            ws.column_dimensions[l].width = min(max(m + 3, 11), 45)
            
    wb_train.save('DATA SKRIPSI/Data_Training_SEE.xlsx')
    print("Berhasil update DATA SKRIPSI/Data_Training_SEE.xlsx")
    
    # 2. Update Data_Testing_SEE.xlsx
    df_test_list = df_all[df_all['dataset_split'] == 'Testing (Live Demo)'].copy()
    df_test_res = pd.read_excel(master_path, sheet_name='Fitur_dan_Hasil_Testing_22')
    df_metrics = pd.read_excel(master_path, sheet_name='Metrik_dan_Evaluasi')
    df_test_traffic = pd.read_excel(master_path, sheet_name='Traffic_Testing_290_Logs')
    
    wb_test = openpyxl.Workbook()
    wb_test.remove(wb_test.active)
    for title, df in [('Daftar_Ekstensi_Testing_22', df_test_list),
                      ('Fitur_dan_Hasil_Testing_22', df_test_res),
                      ('Ringkasan_Metrik_Evaluasi', df_metrics),
                      ('Traffic_Network_Testing', df_test_traffic)]:
        ws = wb_test.create_sheet(title=title)
        ws.views.sheetView[0].showGridLines = True
        ws.append(df.columns.tolist())
        ws.row_dimensions[1].height = 26
        for c in ws[1]:
            c.font = h_font
            c.fill = h_fill
            c.alignment = h_align
            c.border = border
        for r_idx, r in enumerate(df.itertuples(index=False), 2):
            ws.append(list(r))
            for col_idx in range(1, len(df.columns) + 1):
                c = ws.cell(row=r_idx, column=col_idx)
                c.font = d_font
                c.border = border
                if df.columns[col_idx - 1] == 'evaluasi':
                    if str(c.value) == 'BENAR':
                        c.fill = PatternFill(start_color='E2EFDA', end_color='E2EFDA', fill_type='solid')
                        c.font = Font(name='Segoe UI', size=10, bold=True, color='276A3C')
                    else:
                        c.fill = PatternFill(start_color='FCE4D6', end_color='FCE4D6', fill_type='solid')
                        c.font = Font(name='Segoe UI', size=10, bold=True, color='C00000')
        for col in ws.columns:
            l = get_column_letter(col[0].column)
            m = max(len(str(c.value or '')) for c in col)
            ws.column_dimensions[l].width = min(max(m + 3, 11), 45)
            
    wb_test.save('DATA SKRIPSI/Data_Testing_SEE.xlsx')
    print("Berhasil update DATA SKRIPSI/Data_Testing_SEE.xlsx")

if __name__ == '__main__':
    update_auxiliary()
