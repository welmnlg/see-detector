import os
import shutil
import pandas as pd

def main():
    print("==================================================================")
    print("POPULATING ALL 132 EXTENSIONS INTO FINAL ORGANIZED DIRECTORY")
    print("Mode: COPY ONLY (Tidak ada file asli yang diubah/dihapus)")
    print("==================================================================")

    base = os.path.dirname(os.path.abspath(__file__))
    master_excel = os.path.join(base, "Master_Data_Ekstensi_SEE_132_Final.xlsx")
    df_all = pd.read_excel(master_excel, sheet_name="Daftar_132_Ekstensi_Semua")

    target_root = os.path.join(base, "DATASET_DAN_SISTEM_SEE_SKRIPSI_FINAL", "02_Berkas_Fisik_Ekstensi_132")
    os.makedirs(os.path.join(target_root, "Training", "Aman"), exist_ok=True)
    os.makedirs(os.path.join(target_root, "Training", "Rentan"), exist_ok=True)
    os.makedirs(os.path.join(target_root, "Testing", "Aman"), exist_ok=True)
    os.makedirs(os.path.join(target_root, "Testing", "Rentan"), exist_ok=True)

    # 1. SALIN TESTING INDEPENDEN (22 Ekstensi)
    print("\n1. Memproses 22 Ekstensi Testing Independen...")
    df_test = df_all[df_all["dataset_split"] == "Testing (Live Demo)"]
    for idx, r in df_test.iterrows():
        eid = str(r["extension_id"]).strip()
        label = "Aman" if r["label_text"] == "AMAN" else "Rentan"
        src = os.path.join(base, "Live_Demo_Testing", label, eid)
        dst = os.path.join(target_root, "Testing", label, eid)
        if os.path.isdir(src):
            shutil.copytree(src, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git*", "__pycache__"))
        else:
            print(f"   [!] Testing {eid} tidak ditemukan di {src}")

    # 2. SALIN TRAINING TAMBAHAN BARU (22 Ekstensi)
    print("\n2. Memproses 22 Ekstensi Training Tambahan...")
    df_train_new = df_all.iloc[88:110]
    for idx, r in df_train_new.iterrows():
        eid = str(r["extension_id"]).strip()
        label = "Aman" if r["label_text"] == "AMAN" else "Rentan"
        src = os.path.join(base, "Tambahan_Baru_22", label, eid)
        dst = os.path.join(target_root, "Training", label, eid)
        if os.path.isdir(src):
            shutil.copytree(src, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git*", "__pycache__"))
        else:
            print(f"   [!] Tambahan {eid} tidak ditemukan di {src}")

    # 3. SALIN TRAINING AMAN BASELINE (48 Ekstensi)
    print("\n3. Memproses 48 Ekstensi Training Aman Baseline...")
    df_train_aman_base = df_all.iloc[:88]
    df_train_aman_base = df_train_aman_base[df_train_aman_base["label_text"] == "AMAN"]
    
    aman_see_dir = os.path.join(base, "data", "dataset", "aman_see")
    work_dir = os.path.join(base, "see_static_latest", "work")

    for idx, r in df_train_aman_base.iterrows():
        eid = str(r["extension_id"]).strip()
        dst = os.path.join(target_root, "Training", "Aman", eid)
        
        # Cari di data/dataset/aman_see
        src = os.path.join(aman_see_dir, eid)
        if not os.path.isdir(src):
            # Coba cari substring di aman_see
            for item in os.listdir(aman_see_dir):
                if eid.lower() in item.lower():
                    src = os.path.join(aman_see_dir, item)
                    break
        # Jika belum ketemu, cari di see_static_latest/work
        if not os.path.isdir(src) and os.path.exists(work_dir):
            for item in os.listdir(work_dir):
                if eid.lower() in item.lower():
                    src = os.path.join(work_dir, item)
                    break

        if os.path.isdir(src):
            shutil.copytree(src, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git*", "__pycache__"))
        else:
            print(f"   [!] Aman Baseline {eid} tidak ditemukan")

    # 4. SALIN TRAINING RENTAN BASELINE (40 Ekstensi)
    print("\n4. Memproses 40 Ekstensi Training Rentan Baseline...")
    df_train_rentan_base = df_all.iloc[:88]
    df_train_rentan_base = df_train_rentan_base[df_train_rentan_base["label_text"] == "RENTAN"]
    
    rentan_see_dir = os.path.join(base, "data", "dataset", "rentan_see")
    crx_lim_dir = os.path.join(base, "..", "crx_see_lim2025")

    for idx, r in df_train_rentan_base.iterrows():
        eid = str(r["extension_id"]).strip()
        dst = os.path.join(target_root, "Training", "Rentan", eid)
        
        # Cari di data/dataset/rentan_see
        src = os.path.join(rentan_see_dir, eid)
        if not os.path.isdir(src):
            # Coba cari substring di rentan_see (misal dengan/tanpa prefix v4_ dll)
            clean_eid = eid.replace("v4_", "").replace("v5_", "").replace("v6_", "")
            for item in os.listdir(rentan_see_dir):
                if clean_eid.lower() in item.lower():
                    src = os.path.join(rentan_see_dir, item)
                    break
                    
        # Jika belum ketemu, cari di PoC folders
        if not os.path.isdir(src):
            for v in ["v2", "v3", "v4", "v5", "v6", "v7"]:
                p_v = os.path.join(base, "..", f"see-poc-{v}")
                if os.path.exists(p_v):
                    for item in os.listdir(p_v):
                        clean_eid = eid.replace("v4_", "").replace("v5_", "").replace("v6_", "")
                        if clean_eid.lower() in item.lower() and os.path.isdir(os.path.join(p_v, item)):
                            src = os.path.join(p_v, item)
                            break
                if os.path.isdir(src):
                    break

        if os.path.isdir(src):
            shutil.copytree(src, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git*", "__pycache__"))
        else:
            print(f"   [!] Rentan Baseline {eid} tidak ditemukan")

    # HITUNG REKAPITULASI AKHIR
    counts = {
        "Training/Aman": len(os.listdir(os.path.join(target_root, "Training", "Aman"))),
        "Training/Rentan": len(os.listdir(os.path.join(target_root, "Training", "Rentan"))),
        "Testing/Aman": len(os.listdir(os.path.join(target_root, "Testing", "Aman"))),
        "Testing/Rentan": len(os.listdir(os.path.join(target_root, "Testing", "Rentan"))),
    }

    print("\n==================================================================")
    print("REKAPITULASI FINAL BERKAS FISIK EKSTENSI 132:")
    for k, v in counts.items():
        print(f" - {k:<20}: {v} folder ekstensi")
    print(f"TOTAL BERKAS FISIK EKSTENSI TERSUSUN: {sum(counts.values())} dari 132 ekstensi")
    print("==================================================================")

if __name__ == "__main__":
    main()
