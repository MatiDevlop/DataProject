import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.ticker import FuncFormatter
from pathlib import Path

Path("graficas").mkdir(exist_ok=True)

# Cargar datos transformados
df = pd.read_csv("pypi_transformado.csv")
df_descargas = pd.read_csv("pypi_descargas_transformado.csv")

# PREGUNTA 1

df_ordenado = df.sort_values(
    "descargas_ultimos_30_dias", ascending=False
)

plt.figure(figsize=(10, 6))

ax = sns.barplot(
    data=df_ordenado,
    y="paquete",
    x="descargas_ultimos_30_dias",
    color="#2b5c8f"
)

for barra in ax.patches:
    ancho = barra.get_width()

    if pd.notna(ancho):
        ax.annotate(
            f"{ancho:,.0f}",
            (ancho, barra.get_y() + barra.get_height() / 2),
            textcoords="offset points",
            xytext=(5, 0),
            va="center",
            fontsize=8
        )

ax.set_xlim(
    0, df_ordenado["descargas_ultimos_30_dias"].max() * 1.25
)

ax.xaxis.set_major_formatter(
    FuncFormatter(lambda x, pos: f"{x / 1e6:g}M")
)

plt.title("Descargas de Frameworks de Agentes de IA en PyPI")
plt.xlabel("Descargas en los últimos 30 días")
plt.ylabel("Framework")
plt.tight_layout()
plt.savefig("graficas/graf_4_descargas_mensuales.png", dpi=300)
plt.close()


# PREGUNTA 2
df_versiones = df.sort_values(
    "versiones_por_mes", ascending=False
)

plt.figure(figsize=(10, 6))

ax = sns.barplot(
    data=df_versiones,
    y="paquete",
    x="versiones_por_mes",
    color="#2e7d32"
)

# Mostrar el promedio exacto junto a cada barra
for barra in ax.patches:
    ancho = barra.get_width()

    if pd.notna(ancho):
        ax.annotate(
            f"{ancho:.2f}",
            (ancho, barra.get_y() + barra.get_height() / 2),
            textcoords="offset points",
            xytext=(5, 0),
            va="center",
            fontsize=8
        )

ax.set_xlim(
    0, max(1, df_versiones["versiones_por_mes"].max() * 1.15)
)

plt.title("Frecuencia de Publicación de Versiones en PyPI")
plt.xlabel("Promedio de versiones por mes (últimos 6 meses)")
plt.ylabel("Framework")

plt.figtext(
    0.5, 0.01,
    "Nota: se incluyen las versiones preliminares publicadas en PyPI.",
    ha="center",
    fontsize=9
)

plt.tight_layout(rect=[0, 0.04, 1, 1])
plt.savefig("graficas/graf_5_frecuencia_versiones.png", dpi=300)
plt.close()


# PREGUNTA 3
df_descargas = df_descargas.sort_values(
    ["paquete", "mes"]
)

# Los valores no positivos no se representan
# en una escala logarítmica
df_descargas["descargas"] = df_descargas["descargas"].where(
    df_descargas["descargas"] > 0
)

plt.figure(figsize=(14, 7))

ax = sns.lineplot(
    data=df_descargas,
    x="mes",
    y="descargas",
    hue="paquete",
    marker="o",
    linewidth=2,
    palette="tab10"
)

ax.set_yscale("log")

meses = sorted(df_descargas["mes"].unique())

for mes in df_descargas.loc[
    df_descargas["estado"] == "Parcial", "mes"
].unique():

    posicion = meses.index(mes)

    ax.axvspan(
        posicion - 0.15,
        posicion + 0.15,
        color="gray",
        alpha=0.15
    )

# Formato de miles y millones
def formato_descargas(x, pos):
    if x >= 1e6:
        return f"{x / 1e6:g}M"
    elif x >= 1e3:
        return f"{x / 1e3:g}K"
    return f"{x:g}"

ax.yaxis.set_major_formatter(
    FuncFormatter(formato_descargas)
)

plt.title("Evolución Mensual de Descargas en PyPI")
plt.xlabel("Mes")
plt.ylabel("Número de descargas (escala logarítmica)")

plt.legend(
    title="Framework",
    bbox_to_anchor=(1.02, 1),
    loc="upper left"
)

plt.grid(True, linestyle="--", alpha=0.4)

plt.figtext(
    0.5, 0.01,
    "Nota: las zonas sombreadas representan meses con datos parciales.",
    ha="center",
    fontsize=9
)

plt.tight_layout(rect=[0, 0.04, 1, 1])
plt.savefig("graficas/graf_6_evolucion_descargas.png", dpi=300)
plt.close()

# Verificar los resultados
print("Visualización de datos de PyPI completada.")
print("Gráficas generadas en la carpeta graficas:")
print("graf_4_descargas_mensuales.png")
print("graf_5_frecuencia_versiones.png")
print("graf_6_evolucion_descargas.png")
