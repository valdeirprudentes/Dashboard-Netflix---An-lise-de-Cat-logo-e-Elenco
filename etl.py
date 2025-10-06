import pandas as pd
import pyodbc

# 1) Caminho do CSV
csv_path = r"C:\Users\User\Desktop\desafio_soutag\netflix_titles.csv"

# 2) Ler CSV
df = pd.read_csv(csv_path, encoding="utf-8")

# === ETL ===
# Padronização de colunas
df.columns = (
    df.columns.str.strip()
              .str.lower()
              .str.replace(" ", "_")
              .str.replace("-", "_")
)

# Converter datas
df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")

# Separar duration
df["duration_value"] = df["duration"].str.extract(r"(\d+)").astype(float)
df["duration_unit"] = df["duration"].str.extract(r"([A-Za-z]+)$")
# df[["duration_value", "duration_unit"]] = df["duration"].str.extract(r"(\d+)\s*(\w+)")

# Tratar valores nulos
df["country"] = df["country"].fillna("unknown")
df["rating"] = df["rating"].fillna("not_rated")

# Padronizar textos categóricos para minúsculo
cols_texto = ["type", "title", "director", "cast", "country", 
              "rating", "duration_unit", "listed_in"]

for col in cols_texto:
    df[col] = df[col].astype(str).str.lower()

# === Tabelas intermediárias ===

# titles_clean -> base principal
titles_clean = df.copy()

# titles_by_country -> expandir países
titles_by_country = (
    df[["show_id", "country"]]
    .dropna()
    .assign(country=lambda x: x["country"].str.split(","))
    .explode("country")
    .assign(country=lambda x: x["country"].str.strip())
    .drop_duplicates()
)

# titles_by_genre -> expandir gêneros
titles_by_genre = (
    df[["show_id", "listed_in"]]
    .dropna()
    .assign(listed_in=lambda x: x["listed_in"].str.split(","))
    .explode("listed_in")
    .assign(listed_in=lambda x: x["listed_in"].str.strip())
    .rename(columns={"listed_in": "genre"})
    .drop_duplicates()
)

# === Conexão com SQL Server ===
conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=Valdeir\\SQLEXPRESS;"
    "DATABASE=desafio_soutag;"
    "UID=fiocruz;"
    "PWD=fiocruz;"
    "Encrypt=no;TrustServerCertificate=yes"
)
cursor = conn.cursor()

# Função auxiliar para salvar tabelas
def salvar_tabela(df, tabela, colunas):
    cursor.execute(f"IF OBJECT_ID('{tabela}', 'U') IS NOT NULL DROP TABLE {tabela};")
    cols_sql = ", ".join([f"{c} NVARCHAR(MAX)" for c in colunas])
    cursor.execute(f"CREATE TABLE {tabela} ({cols_sql});")
    conn.commit()

    insert_sql = f"INSERT INTO {tabela} ({', '.join(colunas)}) VALUES ({', '.join(['?']*len(colunas))})"
    cursor.fast_executemany = True
    cursor.executemany(insert_sql, df[colunas].astype(str).values.tolist())
    conn.commit()
    print(f"Tabela {tabela} salva com sucesso!")

# Salvar cada tabela
salvar_tabela(titles_clean, "titles_clean", list(titles_clean.columns))
salvar_tabela(titles_by_country, "titles_by_country", ["show_id", "country"])
salvar_tabela(titles_by_genre, "titles_by_genre", ["show_id", "genre"])

conn.close()