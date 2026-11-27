import nbformat
from nbformat.v4 import new_notebook, new_code_cell, new_markdown_cell
import os

base_dir = r"E:\Kuliah\Skripsi\Semhas\extension\see-detector"
nb_path = os.path.join(base_dir, "Thesis_Pipeline", "ML_Comparison_Percobaan1_vs_Percobaan2.ipynb")

nb = new_notebook()

nb.cells.extend([
    new_markdown_cell("# Evaluasi A/B Testing: Pengaruh Ekstensi Evasive pada Performa Model\nNotebook ini membandingkan **Percobaan 1** (Semua ekstensi dimasukkan, 200 data) dengan **Percobaan 2** (Ekstensi tanpa traffic dibuang, 148 data)."),
    
    new_code_cell("""import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

base_dir = os.path.dirname(os.path.abspath(''))
results_dir = os.path.join(base_dir, 'Hasil_Analisis_Baru', 'Dataset_Final')

# Setup Features
features = [
    'permissions_count', 'sensitive_perms_count', 'has_wildcard_cs',
    'dyn_total_reqs', 'dyn_post_reqs', 'dyn_unauth_reqs', 'dyn_unique_domains',
    'cat_CE', 'cat_CLE', 'cat_FH', 'cat_HE', 'cat_HH', 'cat_LF', 'cat_UDown', 'cat_UProf', 'cat_UReq'
]"""),

    new_markdown_cell("## Percobaan 1: Menggunakan 200 Data (Termasuk Ekstensi Pasif/Evasive)"),
    new_code_cell("""df_200 = pd.read_csv(os.path.join(results_dir, 'Dataset_200_Percobaan1.csv'))
features_to_use = [f for f in features if f in df_200.columns]

X1 = df_200[features_to_use].fillna(0)
y1 = df_200['label']

X_train1, X_test1, y_train1, y_test1 = train_test_split(X1, y1, test_size=0.2, random_state=42, stratify=y1)
print(f"Data Train Percobaan 1: {len(X_train1)} (Rentan: {sum(y_train1=='Rentan')}, Aman: {sum(y_train1=='Aman')})")
print(f"Data Test Percobaan 1: {len(X_test1)} (Rentan: {sum(y_test1=='Rentan')}, Aman: {sum(y_test1=='Aman')})")

rf1 = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
rf1.fit(X_train1, y_train1)
y_pred1 = rf1.predict(X_test1)

print(f'\\nAkurasi Percobaan 1: {accuracy_score(y_test1, y_pred1) * 100:.2f}%\\n')
print(classification_report(y_test1, y_pred1))"""),

    new_markdown_cell("## Percobaan 2: Menggunakan 148 Data (Hanya Ekstensi Aktif / Memiliki Traffic)"),
    new_code_cell("""df_148 = pd.read_csv(os.path.join(results_dir, 'Dataset_148_Percobaan2.csv'))

X2 = df_148[features_to_use].fillna(0)
y2 = df_148['label']

X_train2, X_test2, y_train2, y_test2 = train_test_split(X2, y2, test_size=0.2, random_state=42, stratify=y2)
print(f"Data Train Percobaan 2: {len(X_train2)} (Rentan: {sum(y_train2=='Rentan')}, Aman: {sum(y_train2=='Aman')})")
print(f"Data Test Percobaan 2: {len(X_test2)} (Rentan: {sum(y_test2=='Rentan')}, Aman: {sum(y_test2=='Aman')})")

rf2 = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
rf2.fit(X_train2, y_train2)
y_pred2 = rf2.predict(X_test2)

print(f'\\nAkurasi Percobaan 2: {accuracy_score(y_test2, y_pred2) * 100:.2f}%\\n')
print(classification_report(y_test2, y_pred2))"""),

    new_markdown_cell("## Perbandingan Visual (Confusion Matrix)"),
    new_code_cell("""fig, axes = plt.subplots(1, 2, figsize=(12, 5))

sns.heatmap(confusion_matrix(y_test1, y_pred1), annot=True, fmt='d', cmap='Blues', ax=axes[0], xticklabels=rf1.classes_, yticklabels=rf1.classes_)
axes[0].set_title('Percobaan 1 (200 Data)\\nTermasuk Evasive Malware')

sns.heatmap(confusion_matrix(y_test2, y_pred2), annot=True, fmt='d', cmap='Oranges', ax=axes[1], xticklabels=rf2.classes_, yticklabels=rf2.classes_)
axes[1].set_title('Percobaan 2 (148 Data)\\nHanya Malware Aktif')

plt.tight_layout()
plt.show()""")
])

with open(nb_path, "w", encoding="utf-8") as f:
    nbformat.write(nb, f)
