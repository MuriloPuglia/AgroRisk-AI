# -*- coding: utf-8 -*-
"""Visão geral do dataset: como o risco se distribui nas operações registradas."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from dashboard import ui
from dashboard.modelo import carregar_dataset

ORDEM = ["ALTO", "MEDIO", "BAIXO"]

ui.configurar_matplotlib()

try:
    df = carregar_dataset()
except FileNotFoundError:
    ui.cabecalho("Visão geral das operações")
    ui.estado_vazio(
        "dataset",
        "O dataset ainda não foi gerado",
        "Esta página lê <code>data/dataset_agrorisk.csv</code>. Gere o arquivo e volte aqui.",
        comando="python python/gerador_dataset.py",
    )
    st.stop()

ui.cabecalho(
    "Visão geral das operações",
    f"Como o risco se distribui nas {len(df)} operações do dataset de treino, "
    f"descritas por {len(df.columns)} variáveis.",
)

contagem = df["nivel_risco"].value_counts()
total = len(df)
k1, k2, k3, k4 = st.columns(4)
k1.metric("Operações", total, border=True)
for coluna, nivel in zip((k2, k3, k4), ORDEM):
    qtd = int(contagem.get(nivel, 0))
    coluna.metric(f"Risco {ui.NOMES_RISCO[nivel].lower()}", qtd, f"{qtd / total * 100:.0f}% do total",
                  delta_color="off", delta_arrow="off", border=True)

col1, col2 = st.columns(2)

with col1, ui.cartao("por-nivel"):
    st.subheader("Operações por nível de risco")
    fig, ax = plt.subplots(figsize=(5, 3.3))
    valores = [contagem.get(n, 0) for n in ORDEM]
    barras = ax.bar([ui.NOMES_RISCO[n] for n in ORDEM], valores,
                    color=[ui.CORES_RISCO[n] for n in ORDEM], width=0.5)
    for barra, valor in zip(barras, valores):
        ax.text(barra.get_x() + barra.get_width() / 2, barra.get_height() + 1,
                str(valor), ha="center", va="bottom", fontweight="bold")
    ax.set_ylabel("Operações")
    st.pyplot(fig, width="stretch")
    plt.close(fig)

with col2, ui.cartao("umidade"):
    st.subheader("Umidade do solo por nível de risco")
    fig, ax = plt.subplots(figsize=(5, 3.3))
    ordem_box = ["BAIXO", "MEDIO", "ALTO"]
    grupos = [df[df["nivel_risco"] == n]["umidade_solo"].values for n in ordem_box]
    caixas = ax.boxplot(grupos, tick_labels=[ui.NOMES_RISCO[n] for n in ordem_box],
                        patch_artist=True, medianprops={"color": ui.TEXTO, "lw": 2})
    for caixa, nivel in zip(caixas["boxes"], ordem_box):
        caixa.set_facecolor(ui.CORES_RISCO[nivel])
        caixa.set_alpha(0.75)
    ax.set_ylabel("Umidade do solo (%)")
    st.pyplot(fig, width="stretch")
    plt.close(fig)

col3, col4 = st.columns(2)

with col3, ui.cartao("solo"):
    st.subheader("Risco por tipo de solo")
    pivot = pd.crosstab(df["tipo_solo"], df["nivel_risco"])[ORDEM]
    pivot.columns = [ui.NOMES_RISCO[n] for n in ORDEM]
    pivot.index = [str(i).capitalize() for i in pivot.index]
    fig, ax = plt.subplots(figsize=(5, 3.3))
    pivot.plot(kind="bar", ax=ax, stacked=True, color=[ui.CORES_RISCO[n] for n in ORDEM], width=0.55)
    ax.set_ylabel("Operações")
    ax.set_xlabel("")
    ax.tick_params(axis="x", rotation=0)
    ax.legend(title="", loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3)
    st.pyplot(fig, width="stretch")
    plt.close(fig)

with col4, ui.cartao("chuva"):
    st.subheader("Chuva e distância da água")
    fig, ax = plt.subplots(figsize=(5, 3.3))
    for nivel in ["BAIXO", "MEDIO", "ALTO"]:
        sub = df[df["nivel_risco"] == nivel]
        ax.scatter(sub["distancia_agua"], sub["chuva_72h"], c=ui.CORES_RISCO[nivel],
                   label=ui.NOMES_RISCO[nivel], alpha=0.65, s=26)
    ax.set_xlabel("Distância da água (m)")
    ax.set_ylabel("Chuva 72h (mm)")
    ax.legend()
    st.pyplot(fig, width="stretch")
    plt.close(fig)

with st.expander("Dados do dataset"):
    filtro = st.multiselect(
        "Nível de risco", ORDEM, default=ORDEM, format_func=ui.NOMES_RISCO.get,
    )
    df_filtrado = df[df["nivel_risco"].isin(filtro)]
    st.dataframe(df_filtrado, width="stretch", height=350, hide_index=True)
    st.caption(f"{len(df_filtrado)} de {total} operações.")
