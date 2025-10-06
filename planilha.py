import pandas as pd

# 1) Caminho do arquivo
csv_path = r"C:\Users\User\Desktop\desafio_soutag\netflix_titles.csv"

# 2) Ler CSV
df = pd.read_csv(csv_path, encoding="utf-8")

# 3) Renomear colunas para snake_case
df.columns = (
    df.columns.str.strip()
              .str.lower()
              .str.replace(" ", "_")
              .str.replace("-", "_")
)

# 4) Converter data
df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")

# 5) Separar duração
df["duration_value"] = df["duration"].str.extract(r"(\d+)").astype(float)
df["duration_unit"] = df["duration"].str.extract(r"([A-Za-z]+)$")

# 6) Tratar valores nulos
df["country"] = df["country"].fillna("unknown")
df["rating"] = df["rating"].fillna("not_rated")

# 7) Padronizar texto em colunas categóricas
for col in ["type", "rating", "duration_unit"]:
    df[col] = df[col].str.lower()

# 8) Preview
print(df.head())
print(df.info())
