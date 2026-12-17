import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from pathlib import Path

# Crear carpeta para las gráficas
Path("graficas").mkdir(exist_ok=True)

df = pd.read_csv("github_transformado.csv")
colores = {"Python": "#1f77b4", "TypeScript": "#ff7f0e"}

# Escala simple para el tamaño de las burbujas según antigüedad
min_ant, max_ant = df["antiguedad_meses"].min(), df["antiguedad_meses"].max()
tamanos = 120 + ((df["antiguedad_meses"] - min_ant) / max(max_ant - min_ant, 1)) * 280

fig, ax = plt.subplots(figsize=(11, 6.5))

# 1. Graficar cada lenguaje por separado para que la leyenda de color sea independiente
for lang, grupo in df.groupby("lenguaje_principal"):
    ax.scatter(
        grupo["estrellas"],
        grupo["forks"],
        s=tamanos.loc[grupo.index],
        c=colores.get(lang, "#555555"),
        alpha=0.85,
        label=lang,
    )

plt.xscale("log")
plt.yscale("log")

# Etiquetas con cajita blanca
for _, fila in df.iterrows():
    ax.annotate(
        fila["repo"],
        (fila["estrellas"], fila["forks"]),
        xytext=(6, 6),
        textcoords="offset points",
        fontsize=8.5,
        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#cccccc", alpha=0.9),
    )

# 2. Cuadro 1: Lenguaje principal
leg_lang = ax.legend(
    title="lenguaje_principal",
    loc="upper left",
    frameon=True,
    facecolor="white",
    edgecolor="#cccccc",
)
ax.add_artist(leg_lang)

# 3. Cuadro 2: Antigüedad en meses (en otro cuadro aparte)
muestras_ant = np.linspace(min_ant, max_ant, 4)
handles_size = [
    ax.scatter([], [], s=120 + ((m - min_ant) / max(max_ant - min_ant, 1)) * 280, color="#666666", alpha=0.8)
    for m in muestras_ant
]
labels_size = [f"{m:.0f} meses" for m in muestras_ant]

ax.legend(
    handles_size,
    labels_size,
    title="antiguedad_meses",
    loc="upper left",
    bbox_to_anchor=(0.0, 0.72),  # Debajo del primer cuadro, en su propio recuadro
    frameon=True,
    facecolor="white",
    edgecolor="#cccccc",
)

plt.title("Estrellas vs. Forks por Framework", fontsize=13, fontweight="bold")
plt.xlabel("Estrellas (escala log)")
plt.ylabel("Forks (escala log)")
plt.grid(True, linestyle="--", alpha=0.4)
plt.tight_layout()
plt.savefig("graficas/graf_1_estrellas_vs_forks.png", dpi=300)

# PREGUNTA 2: ¿Existe relación entre el número de contribuidores y el número de estrellas de cada framework?
fig, ax = plt.subplots(figsize=(11, 6.5))

# Escala logarítmica antes de graficar para que la tendencia se ajuste en el espacio log
plt.xscale("log")
plt.yscale("log")

# Dispersión + línea de tendencia
sns.regplot(
    data=df,
    x="estrellas",
    y="contribuidores",
    scatter_kws={"s": 110, "alpha": 0.85, "color": "#2b5c8f"},
    line_kws={"linestyle": "--", "color": "#d9534f", "alpha": 0.8},
    ax=ax,
)

# Desplazamientos (dx, dy) en puntos para separar etiquetas cercanas
offsets = {
    "langchain": (8, 8),
    "langgraph": (8, -14),
    "crewAI": (8, 8),
    "autogen": (8, -14),
    "llama_index": (8, 8),
    "smolagents": (8, -14),
    "pydantic-ai": (8, 8),
    "openai-agents-python": (8, 8),
    "adk-python": (-65, 8),
    "mastra": (8, -14),
}

for _, fila in df.iterrows():
    nombre = fila["repo"]
    dx, dy = offsets.get(nombre, (8, 6))
    ax.annotate(
        nombre,
        (fila["estrellas"], fila["contribuidores"]),
        xytext=(dx, dy),
        textcoords="offset points",
        fontsize=8.5,
        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#cccccc", alpha=0.9),
    )

plt.title("Relación entre Contribuidores y Estrellas (Escala Log)", fontsize=13, fontweight="bold")
plt.xlabel("Estrellas (escala log)")
plt.ylabel("Contribuidores (escala log)")
plt.grid(True, which="major", linestyle="--", alpha=0.4)
plt.tight_layout()
plt.savefig("graficas/graf_2_contribuidores_vs_estrellas.png", dpi=300)

# PREGUNTA 3: ¿Qué frameworks resuelven un mayor porcentaje de sus issues?
df_issues = df.sort_values("pct_issues_resueltos", ascending=True)

plt.figure(figsize=(10, 6))
ax = sns.barplot(
    data=df_issues,
    y="repo",
    x="pct_issues_resueltos",
    color="#2e7d32"
)

# Mostrar el porcentaje exacto al lado de cada barra
for barra in ax.patches:
    ancho = barra.get_width()
    if pd.notna(ancho):
        ax.annotate(
            f"{ancho:.1f}%",
            (ancho, barra.get_y() + barra.get_height() / 2),
            textcoords="offset points",
            xytext=(5, 0),
            va="center",
            fontsize=8
        )

plt.xlim(0, 105)
plt.title("Porcentaje de Issues Resueltos por Framework")
plt.xlabel("Porcentaje de issues cerrados sobre el total (%)")
plt.ylabel("Framework")
plt.tight_layout()
plt.savefig("graficas/graf_3_issues_resueltos.png", dpi=300)