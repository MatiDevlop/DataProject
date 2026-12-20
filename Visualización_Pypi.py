import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import plotly.express as px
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

df_ordenado["etiqueta"] = df_ordenado.apply(
    lambda fila: f"{fila['paquete']} ({fila['descargas_ultimos_30_dias']:,.0f})",
    axis=1
)

fig = px.pie(
    df_ordenado,
    names="etiqueta",
    values="descargas_ultimos_30_dias",
    hole=0.4,
    title="Descargas de Frameworks de Agentes de IA en PyPI",
    color_discrete_sequence=px.colors.qualitative.Plotly
)

fig.update_traces(
    textinfo="percent",
    textposition="inside",
    marker=dict(line=dict(color="white", width=1))
)

fig.update_layout(
    template="plotly_white",
    legend_title_text="Framework (descargas en 30 días)",
    width=1100,
    height=600,
    title_x=0.5,
    annotations=[
        dict(
            text="Últimos<br>30 días",
            x=0.5,
            y=0.5,
            font_size=16,
            showarrow=False
        )
    ]
)

fig.write_image(
    "graficas/graf_4_descargas_mensuales.png",
    scale=3
)


# PREGUNTA 2

df_versiones = pd.read_csv(
    "pypi_versiones_transformado.csv"
)

df_versiones["fecha_publicacion"] = pd.to_datetime(
    df_versiones["fecha_publicacion"],
    format="ISO8601",
    utc=True
)

df_versiones["mes"] = df_versiones[
    "fecha_publicacion"
].dt.strftime("%Y-%m")

meses = sorted(df_descargas["mes"].unique())

df_versiones = df_versiones[
    df_versiones["mes"].isin(meses)
]

tabla = df_versiones.groupby(
    ["paquete", "mes"]
).size().unstack(fill_value=0)

tabla = tabla.reindex(
    index=df["paquete"],
    columns=meses,
    fill_value=0
)

orden = tabla.sum(axis=1).sort_values(
    ascending=False
).index

tabla = tabla.loc[orden]

# Mostrar la cantidad exacta de versiones por mes
fig = px.imshow(
    tabla,
    text_auto=True,
    aspect="auto",
    color_continuous_scale="Greens",
    labels={
        "x": "Mes",
        "y": "Framework",
        "color": "Versiones"
    },
    title="Frecuencia de Publicación de Versiones en PyPI"
)

fig.update_layout(
    template="plotly_white",
    width=1000,
    height=600,
    title_x=0.5
)

fig.update_xaxes(
    type="category",
    side="bottom"
)

fig.write_image(
    "graficas/graf_5_frecuencia_versiones.png",
    scale=3
)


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
plt.tight_layout()
plt.savefig("graficas/graf_6_evolucion_descargas.png", dpi=300)
plt.close()

# Verificar los resultados
print("Visualización de datos de PyPI completada.")
print("Gráficas generadas en la carpeta graficas:")
print("graf_4_descargas_mensuales.png")
print("graf_5_frecuencia_versiones.png")
print("graf_6_evolucion_descargas.png")