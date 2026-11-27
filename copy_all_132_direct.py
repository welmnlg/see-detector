import os
import shutil
import pandas as pd

def main():
    base = os.path.dirname(os.path.abspath(__file__))
    target_root = os.path.join(base, "DATASET_DAN_SISTEM_SEE_SKRIPSI_FINAL", "02_Berkas_Fisik_Ekstensi_132")
    
    t_train_aman = os.path.join(target_root, "Training", "Aman")
    t_train_rentan = os.path.join(target_root, "Training", "Rentan")
    t_test_aman = os.path.join(target_root, "Testing", "Aman")
    t_test_rentan = os.path.join(target_root, "Testing", "Rentan")
    
    for d in [t_train_aman, t_train_rentan, t_test_aman, t_test_rentan]:
        os.makedirs(d, exist_ok=True)

    master_excel = os.path.join(base, "Master_Data_Ekstensi_SEE_132_Final.xlsx")
    df_all = pd.read_excel(master_excel, sheet_name="Daftar_132_Ekstensi_Semua")

    # 1. Testing Aman (11)
    print("1. Menyalin Testing Aman (11)...")
    src_test_aman = os.path.join(base, "Live_Demo_Testing", "Aman")
    for item in os.listdir(src_test_aman):
        s = os.path.join(src_test_aman, item)
        d = os.path.join(t_test_aman, item)
        if os.path.isdir(s):
            shutil.copytree(s, d, dirs_exist_ok=True)

    # 2. Testing Rentan (11)
    print("2. Menyalin Testing Rentan (11)...")
    src_test_rentan = os.path.join(base, "Live_Demo_Testing", "Rentan")
    for item in os.listdir(src_test_rentan):
        s = os.path.join(src_test_rentan, item)
        d = os.path.join(t_test_rentan, item)
        if os.path.isdir(s):
            shutil.copytree(s, d, dirs_exist_ok=True)

    # 3. Training Aman Tambahan (11)
    print("3. Menyalin Training Aman Tambahan (11)...")
    src_tambahan_aman = os.path.join(base, "Tambahan_Baru_22", "Aman")
    for item in os.listdir(src_tambahan_aman):
        s = os.path.join(src_tambahan_aman, item)
        d = os.path.join(t_train_aman, item)
        if os.path.isdir(s):
            shutil.copytree(s, d, dirs_exist_ok=True)

    # 4. Training Rentan Tambahan (11)
    print("4. Menyalin Training Rentan Tambahan (11)...")
    src_tambahan_rentan = os.path.join(base, "Tambahan_Baru_22", "Rentan")
    for item in os.listdir(src_tambahan_rentan):
        s = os.path.join(src_tambahan_rentan, item)
        d = os.path.join(t_train_rentan, item)
        if os.path.isdir(s):
            shutil.copytree(s, d, dirs_exist_ok=True)

    # 5. Training Aman Baseline (48) dari data/dataset/aman_see
    print("5. Menyalin Training Aman Baseline (48)...")
    src_aman_see = os.path.join(base, "data", "dataset", "aman_see")
    for item in os.listdir(src_aman_see):
        s = os.path.join(src_aman_see, item)
        d = os.path.join(t_train_aman, item)
        if os.path.isdir(s):
            shutil.copytree(s, d, dirs_exist_ok=True)

    # 6. Training Rentan Baseline (40) dari data/dataset/rentan_see yang ada di Master Data
    print("6. Menyalin Training Rentan Baseline (40)...")
    df_rentan_base = df_all.iloc[:88]
    df_rentan_base = df_rentan_base[df_rentan_base["label_text"] == "RENTAN"]
    rentan_base_eids = [str(x).strip() for x in df_rentan_base["extension_id"].tolist()]
    
    src_rentan_see = os.path.join(base, "data", "dataset", "rentan_see")
    for item in os.listdir(src_rentan_see):
        # Cocokkan dengan master data rentan
        clean_item = item.replace("v4_", "").replace("v5_", "").replace("v6_", "")
        matched = False
        for eid in rentan_base_eids:
            clean_eid = eid.replace("v4_", "").replace("v5_", "").replace("v6_", "")
            if clean_item.lower() == clean_eid.lower() or item.lower() == eid.lower() or eid.lower() in item.lower():
                matched = True
                d = os.path.join(t_train_rentan, eid)
                s = os.path.join(src_rentan_see, item)
                if os.path.isdir(s):
                    shutil.copytree(s, d, dirs_exist_ok=True)
                break

    # Cek jumlah akhir
    cnt_train_aman = len(os.listdir(t_train_aman))
    cnt_train_rentan = len(os.listdir(t_train_rentan))
    cnt_test_aman = len(os.listdir(t_test_aman))
    cnt_test_rentan = len(os.listdir(t_test_rentan))

    print("\n==================================================================")
    print("HASIL AKHIR PENYUSUNAN 132 EKSTENSI FISIK:")
    print(f" - Training/Aman   : {cnt_train_aman} folder ekstensi")
    print(f" - Training/Rentan : {cnt_train_rentan} folder ekstensi")
    print(f" - Testing/Aman    : {cnt_test_aman} folder ekstensi")
    print(f" - Testing/Rentan  : {cnt_test_rentan} folder ekstensi")
    print(f"TOTAL BERKAS FISIK EKSTENSI : {cnt_train_aman + cnt_train_rentan + cnt_test_aman + cnt_test_rentan}")
    print("==================================================================")

if __name__ == "__main__":
    main()
