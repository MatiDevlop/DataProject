import numpy as np
import pandas as pd

# Cargar datos crudos
df = pd.read_csv("github.csv")

# Separar owner y repo
df[["owner", "repo"]] = df["repositorio"].str.split("/", expand=True)

# Asegurar columnas numéricas
cols_num = ["estrellas", "forks", "contribuidores", "issues_abiertos", "issues_cerrados"]
for col in cols_num:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Fechas y antigüedad
df["fecha_creacion"] = pd.to_datetime(df["fecha_creacion"], utc=True)
ahora_utc = pd.Timestamp.now(tz="UTC")
df["antiguedad_dias"] = (ahora_utc - df["fecha_creacion"]).dt.days
df["antiguedad_meses"] = (df["antiguedad_dias"] / 30.44).round(1)

# Total y porcentaje de issues resueltos
total_issues = df["issues_abiertos"] + df["issues_cerrados"]
df["pct_issues_resueltos"] = np.where(
    total_issues > 0,
    (df["issues_cerrados"] / total_issues) * 100,
    np.nan
).round(2)

# Métricas de relación y proporción
estrellas_seguras = df["estrellas"].replace(0, np.nan)
df["contribuidores_por_1k_estrellas"] = ((df["contribuidores"] / estrellas_seguras) * 1000).round(2)
df["proporcion_forks_estrellas"] = (df["forks"] / estrellas_seguras).round(4)
df["estrellas_por_mes"] = (df["estrellas"] / df["antiguedad_meses"].replace(0, np.nan)).round(1)

# Guardar resultado limpio
df.to_csv("github_transformado.csv", index=False)