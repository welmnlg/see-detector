import nbformat
from nbformat.v4 import new_notebook, new_code_cell, new_markdown_cell
import os

base_dir = r"E:\Kuliah\Skripsi\Semhas\extension\see-detector"
nb_path = os.path.join(base_dir, "Thesis_Pipeline", "see_ml_evaluation_200_data.ipynb")

nb = new_notebook()

nb.cells.extend([
    new_markdown_cell("# Evaluasi Model SEE (Dataset Baru: 200 Ekstensi)\nNotebook ini dibuat terpisah agar tidak menimpa model v12 sebelumnya. Notebook ini melatih model dengan dataset yang telah ditambah."),
    new_code_cell("""import pandas as pd\nimport numpy as np\nimport os\nimport joblib\nimport matplotlib.pyplot as plt\nimport seaborn as sns\nfrom sklearn.ensemble import RandomForestClassifier\nfrom sklearn.metrics import accuracy_score, classification_report, confusion_matrix\nfrom sklearn.model_selection import StratifiedKFold, cross_val_score\n\nbase_dir = os.path.dirname(os.path.abspath(''))\nresults_dir = os.path.join(base_dir, 'Thesis_Pipeline', 'results')\nmodels_dir = os.path.join(base_dir, 'Thesis_Pipeline', 'models')\nos.makedirs(models_dir, exist_ok=True)"""),
    new_markdown_cell("## 1. Load Dataset Training (v13)"),
    new_code_cell("""# PASTIKAN hasil merge dataset dinamakan 'dataset_v13_raw.csv'\ntrain_path = os.path.join(results_dir, 'dataset_v13_raw.csv')\n\nif not os.path.exists(train_path):\n    print(f'File tidak ditemukan: {train_path}')\nelse:\n    df_train = pd.read_csv(train_path)\n    print('Shape Training:', df_train.shape)\n    display(df_train['label'].value_counts())"""),
    new_markdown_cell("## 2. Definisi Fitur"),
    new_code_cell("""features = [\n    'permissions_count', 'sensitive_perms_count', 'has_wildcard_cs',\n    'dyn_total_reqs', 'dyn_cs_reqs', 'dyn_sw_reqs', 'dyn_post_reqs',\n    'dyn_unauth_reqs', 'dyn_unique_domains', 'dyn_ratio_unauth', 'dyn_ratio_post',\n    'dyn_payload_has_url', 'dyn_payload_has_html', 'dyn_payload_has_sensitive',\n    'dyn_telemetry_leak', 'dyn_obfs_b64', 'has_any_traffic', 'cs_x_unauth_reqs',\n    'sens_perms_x_leakage', 'is_high_risk_dynamic',\n    'cat_CE', 'cat_CLE', 'cat_FH', 'cat_HE', 'cat_HH', 'cat_LF', 'cat_UDown', 'cat_UProf', 'cat_UReq'\n]\n\nX_train = df_train[features].fillna(0)\ny_train = df_train['label']"""),
    new_markdown_cell("## 3. Training & Cross Validation (Model v13)"),
    new_code_cell("""rf = RandomForestClassifier(n_estimators=150, max_depth=15, random_state=42, class_weight='balanced')\ncv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)\n\ncv_scores = cross_val_score(rf, X_train, y_train, cv=cv, scoring='accuracy')\nprint(f'CV Accuracy: {cv_scores.mean()*100:.2f}% (+/- {cv_scores.std()*100:.2f}%)')\n\nrf.fit(X_train, y_train)\n\n# Save dengan nama v13\nmodel_path = os.path.join(models_dir, 'see_rf_model_v13_200_data.pkl')\njoblib.dump(rf, model_path)\nprint(f'Model disimpan: {model_path}')"""),
    new_markdown_cell("## 4. Testing (Testing Baru - 50 Ekstensi)"),
    new_code_cell("""# TODO: Load Test Dataset\n# X_test = df_test[features].fillna(0)\n# y_test = df_test['label']\n# y_pred = rf.predict(X_test)\n# print(classification_report(y_test, y_pred))\n# cm = confusion_matrix(y_test, y_pred)\n# sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')\n# plt.show()""")
])

with open(nb_path, "w", encoding="utf-8") as f:
    nbformat.write(nb, f)
print("Berhasil membuat Notebook terpisah.")
