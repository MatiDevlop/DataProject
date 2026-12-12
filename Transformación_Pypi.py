
import numpy as np
import pandas as pd

df = pd.read_csv("pypi.csv", dtype={"version_actual": str})
df_versiones = pd.read_csv("pypi_versiones.csv", dtype={"version": str})
df_descargas = pd.read_csv("pypi_descargas.csv")

# Eliminar registros duplicados y paquetes vacíos
df = df.dropna(subset=["paquete"])
df_versiones = df_versiones.dropna(subset=["paquete", "version"])
df_descargas = df_descargas.dropna(subset=["paquete", "mes"])

for datos in [df, df_versiones, df_descargas]:
    datos["paquete"] = datos["paquete"].str.strip().str.lower()

df = df.drop_duplicates(subset=["paquete"])
df_versiones = df_versiones.drop_duplicates(subset=["paquete", "version"])
df_descargas = df_descargas.drop_duplicates(subset=["paquete", "mes"])

cols_num = [
    "total_versiones",
    "versiones_con_fecha",
    "versiones_ultimos_seis_meses",
    "descargas_diarias",
    "descargas_semanales",
    "descargas_ultimos_30_dias"
]

for col in cols_num:
    df[col] = pd.to_numeric(df[col], errors="coerce")

for col in ["descargas", "dias_disponibles", "dias_esperados"]:
    df_descargas[col] = pd.to_numeric(
        df_descargas[col], errors="coerce"
    )

for col in ["primera_publicacion", "ultima_publicacion", "fecha_extraccion"]:
    df[col] = pd.to_datetime(
        df[col], format="ISO8601", errors="coerce", utc=True
    )

df_versiones["fecha_publicacion"] = pd.to_datetime(
    df_versiones["fecha_publicacion"],
    format="ISO8601",
    errors="coerce",
    utc=True
)

df_versiones = df_versiones.dropna(subset=["fecha_publicacion"])

df_descargas["mes"] = pd.to_datetime(
    df_descargas["mes"], format="%Y-%m", errors="coerce"
).dt.to_period("M")

df_descargas = df_descargas.dropna(subset=["mes"])

df["licencia"] = df["licencia"].fillna("No especificada")
df["licencia"] = df["licencia"].str.strip()
df["licencia"] = df["licencia"].replace({
    "MIT License": "MIT",
    "": "No especificada"
})

# Antigüedad de cada framework
df["antiguedad_dias"] = (
    df["fecha_extraccion"] - df["primera_publicacion"]
).dt.days

df["antiguedad_meses"] = (
    df["antiguedad_dias"] / 30.44
).round(1)

# Frecuencia promedio de versiones por mes
df["versiones_por_mes"] = (
    df["versiones_ultimos_seis_meses"] / 6
).round(2)

# Días desde la ultima publicacion
df["dias_desde_ultima_version"] = (
    df["fecha_extraccion"] - df["ultima_publicacion"]
).dt.days

# Porcentaje de los datos mensuales
df_descargas["pct_cobertura"] = (
    df_descargas["dias_disponibles"] /
    df_descargas["dias_esperados"].replace(0, np.nan) * 100
).round(2)

# Promedio diario de descargas por mes
df_descargas["promedio_descargas_diarias"] = (
    df_descargas["descargas"] /
    df_descargas["dias_disponibles"].replace(0, np.nan)
).round(2)

df_versiones = df_versiones.sort_values(
    ["paquete", "fecha_publicacion"]
)

df_descargas = df_descargas.sort_values(
    ["paquete", "mes"]
)

# Guardar los datos transformados
df.to_csv("pypi_transformado.csv", index=False)
df_versiones.to_csv("pypi_versiones_transformado.csv", index=False)
df_descargas.to_csv("pypi_descargas_transformado.csv", index=False)

# Verificar los resultados
print("Transformación de datos de PyPI completada.")
print(f"Frameworks procesados: {len(df)}")
print(f"Versiones procesadas: {len(df_versiones)}")
print(f"Registros de descargas procesados: {len(df_descargas)}")

print("\nArchivos generados:")
print("pypi_transformado.csv")
print("pypi_versiones_transformado.csv")
print("pypi_descargas_transformado.csv")
