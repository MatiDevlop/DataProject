import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from pathlib import Path

# Crear carpeta para las gráficas
Path("graficas").mkdir(exist_ok=True)

df = pd.read_csv("github_transformado.csv")

# PREGUNTA 1: ¿Qué frameworks de agentes de IA tienen más estrellas y forks?
# Ordenar por estrellas de mayor a menor para facilitar la lectura
df_ordenado = df.sort_values("estrellas", ascending=True)

fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharey=True)

# Gráfico izquierdo: Estrellas
sns.barplot(data=df_ordenado, y="repo", x="estrellas", ax=axes[0], color="#2b5c8f")
axes[0].set_title("Estrellas por Framework")
axes[0].set_xlabel("Número de estrellas")
axes[0].set_ylabel("Framework (repositorio)")

# Gráfico derecho: Forks
sns.barplot(data=df_ordenado, y="repo", x="forks", ax=axes[1], color="#5b9bd5")
axes[1].set_title("Forks por Framework")
axes[1].set_xlabel("Número de forks")
axes[1].set_ylabel("")

plt.suptitle("Popularidad y bifurcación en GitHub (10 Frameworks de Agentes de IA)", fontsize=13)
plt.tight_layout()
plt.savefig("graficas/graf_1_estrellas_forks.png", dpi=300)

# PREGUNTA 2: ¿Existe relación entre el número de contribuidores y el número de estrellas de cada framework?
plt.figure(figsize=(10, 6))
ax = sns.scatterplot(
    data=df,
    x="estrellas",
    y="contribuidores",
    hue="lenguaje_principal",
    s=110
)

# Etiquetar cada punto con el nombre del framework
for _, fila in df.iterrows():
    ax.annotate(
        fila["repo"],
        (fila["estrellas"], fila["contribuidores"]),
        textcoords="offset points",
        xytext=(6, 4),
        fontsize=8
    )

plt.title("Relación entre Contribuidores y Estrellas en GitHub")
plt.xlabel("Estrellas")
plt.ylabel("Número de contribuidores")
plt.grid(True, linestyle="--", alpha=0.4)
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