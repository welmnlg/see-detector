import pandas as pd

input_path = r"E:\Kuliah\Skripsi\Semhas\extension\see-detector\Thesis_Pipeline\results\dataset_v13.csv"
output_path = r"E:\Kuliah\Skripsi\Semhas\extension\see-detector\Thesis_Pipeline\results\dataset_v13_comma.csv"

df = pd.read_csv(
    input_path,
    sep=None,
    engine="python",
    encoding="utf-8-sig"
)

df.to_csv(
    output_path,
    sep=",",
    index=False,
    encoding="utf-8-sig"
)

print("File berhasil disimpan:", output_path)
print("Jumlah baris:", len(df))
print("Kolom:", list(df.columns))