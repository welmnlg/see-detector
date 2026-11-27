import os, json, sys
import pandas as pd

base_dir = r"E:\Kuliah\Skripsi\Semhas\extension\see-detector"
sys.path.append(base_dir)
from see_static_latest.see_engine import analyze_extension_dir

def run_static_for_folder(input_folder, output_csv_path, output_json_dir):
    os.makedirs(output_json_dir, exist_ok=True)
    items = sorted([d for d in os.listdir(input_folder) if os.path.isdir(os.path.join(input_folder, d))])
    
    results = []
    for folder in items:
        full_path = os.path.join(input_folder, folder)
        json_path = os.path.join(output_json_dir, f"{folder}.json")
        
        try:
            report = analyze_extension_dir(full_path)
        except:
            report = {}
            
        features = report.get('features', {})
        cats = report.get('categories', []) # ini adalah list of strings, misal ['UProf', 'CE']
        if not isinstance(cats, list): cats = []
        
        res_dict = {
            'extension_id': folder,
            'permissions_count': features.get('permissions_count', 0),
            'sensitive_perms_count': features.get('sensitive_perms_count', 0),
            'has_wildcard_cs': features.get('has_wildcard_cs', 0),
            # Ekstrak semua kategori serangan dari list
            'cat_CE': 1 if 'CE' in cats else 0,
            'cat_CLE': 1 if 'CLE' in cats else 0,
            'cat_FH': 1 if 'FH' in cats else 0,
            'cat_HE': 1 if 'HE' in cats else 0,
            'cat_HH': 1 if 'HH' in cats else 0,
            'cat_LF': 1 if 'LF' in cats else 0,
            'cat_UDown': 1 if 'UDown' in cats else 0,
            'cat_UProf': 1 if 'UProf' in cats else 0,
            'cat_UReq': 1 if 'UReq' in cats else 0,
        }
        results.append(res_dict)
        
    pd.DataFrame(results).to_csv(output_csv_path, index=False)

if __name__ == "__main__":
    hasil_dir = os.path.join(base_dir, "Hasil_Analisis_Baru")
    
    # 1. Aman
    run_static_for_folder(
        os.path.join(base_dir, "data", "extracted", "kandidat_tambahan_90_aman"),
        os.path.join(hasil_dir, "Statis", "statis_aman_41.csv"),
        os.path.join(hasil_dir, "Statis", "Aman_JSON")
    )
    
    # 2. Rentan
    run_static_for_folder(
        os.path.join(base_dir, "data", "extracted", "kandidat_tambahan_90_rentan"),
        os.path.join(hasil_dir, "Statis", "statis_rentan_49.csv"),
        os.path.join(hasil_dir, "Statis", "Rentan_JSON")
    )
