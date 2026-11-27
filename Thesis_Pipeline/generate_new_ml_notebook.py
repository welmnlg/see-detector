import nbformat
from nbformat.v4 import new_notebook, new_code_cell, new_markdown_cell
import os

base_dir = r"E:\Kuliah\Skripsi\Semhas\extension\see-detector"
nb_path = os.path.join(base_dir, "Thesis_Pipeline", "ML_Training_200_Dataset.ipynb")

nb = new_notebook()

nb.cells.extend([
    new_markdown_cell("# Skripsi SEE Detection - Final ML Training (200 Ekstensi)\nNotebook ini khusus dibuat untuk melatih model dengan dataset akhir yang telah dibersihkan dan digabungkan (110 lama + 90 baru = 200). Notebook ini TERPISAH dari file Anda yang lama agar tidak ada yang tertimpa."),
    
    new_code_cell("""import pandas as pd\nimport numpy as np\nimport os\nimport joblib\nimport matplotlib.pyplot as plt\nimport seaborn as sns\nfrom sklearn.ensemble import RandomForestClassifier\nfrom sklearn.metrics import accuracy_score, classification_report, confusion_matrix\nfrom sklearn.model_selection import train_test_split, cross_val_score\n\nbase_dir = os.path.dirname(os.path.abspath(''))\nresults_dir = os.path.join(base_dir, 'Hasil_Analisis_Baru', 'Dataset_Final')\nmodels_dir = os.path.join(base_dir, 'Hasil_Analisis_Baru', 'Models')\nos.makedirs(models_dir, exist_ok=True)"""),
    
    new_markdown_cell("## 1. Memuat Dataset 200 Ekstensi"),
    new_code_cell("""# Membaca dataset 200 yang sudah bersih\ndata_path = os.path.join(results_dir, 'Dataset_200_Final_Bersih.csv')\n\nif not os.path.exists(data_path):\n    print(f'ERROR: File tidak ditemukan di {data_path}')\nelse:\n    df = pd.read_csv(data_path)\n    print(f'Total Ekstensi: {len(df)}')\n    display(df['label'].value_counts())\n    display(df.head())"""),
    
    new_markdown_cell("## 2. Pemilihan Fitur (Feature Engineering)"),
    new_code_cell("""# Pastikan Anda menyesuaikan daftar fitur ini dengan kolom yang benar-benar ada di CSV Anda\nfeatures = [\n    'permissions_count', 'sensitive_perms_count', 'has_wildcard_cs',\n    'dyn_total_reqs', 'dyn_post_reqs', 'dyn_unauth_reqs', 'dyn_unique_domains',\n    'cat_CE', 'cat_CLE', 'cat_FH', 'cat_HE', 'cat_HH', 'cat_LF', 'cat_UDown', 'cat_UProf', 'cat_UReq'\n]\n\n# Filter fitur yang benar-benar ada di dataframe\nfeatures_to_use = [f for f in features if f in df.columns]\nprint("Fitur yang digunakan:", features_to_use)\n\nX = df[features_to_use].fillna(0)\ny = df['label']\n\n# Split Dataset (80% Train, 20% Test)\nX_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)"""),
    
    new_markdown_cell("## 3. Pelatihan Model (Random Forest)"),
    new_code_cell("""# Membuat dan Melatih Model\nrf = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)\nrf.fit(X_train, y_train)\n\n# Simpan Model ke Folder Baru\nmodel_path = os.path.join(models_dir, 'Model_SEE_RF_200.pkl')\njoblib.dump(rf, model_path)\nprint(f'Model berhasil disimpan di: {model_path}')"""),
    
    new_markdown_cell("## 4. Evaluasi Model"),
    new_code_cell("""y_pred = rf.predict(X_test)\nprint(f'Akurasi Model: {accuracy_score(y_test, y_pred) * 100:.2f}%\\n')\nprint(classification_report(y_test, y_pred))\n\n# Confusion Matrix\ncm = confusion_matrix(y_test, y_pred)\nplt.figure(figsize=(6,4))\nsns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=rf.classes_, yticklabels=rf.classes_)\nplt.title('Confusion Matrix - 200 Dataset')\nplt.ylabel('Aktual')\nplt.xlabel('Prediksi')\nplt.show()""")
])

with open(nb_path, "w", encoding="utf-8") as f:
    nbformat.write(nb, f)
