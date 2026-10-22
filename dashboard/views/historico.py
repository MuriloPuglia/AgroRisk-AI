# -*- coding: utf-8 -*-
"""Histórico de operações: todas as operações avaliadas, com filtros e exportação."""

import os

import pandas as pd
import streamlit as st

from dashboard import ui

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_PATH = os.path.join(ROOT, "data", "dataset_agrorisk.csv")

ORDEM = ["ALTO", "MEDIO", "BAIXO"]
NOMES_PNEU = {"padrao": "Padrão", "esteira": "Esteira", "alta_flutuacao": "Alta flutuação"}
COLUNAS = {
    "id": "ID",
    "equipamento": "Equipamento",
    "chuva_72h": "Chuva 72h (mm)",
    "umidade_solo": "Umidade (%)",
    "declividade": "Declividade (°)",
    "distancia_agua": "Dist. água (m)",
    "temperatura": "Temp. (°C)",
    "tipo_solo": "Solo",
    "tipo_pneu": "Pneu",
    "peso_equipamento": "Peso (kg)",
    "hora_operacao": "Hora",
    "historico_atolamentos": "Atolamentos",
    "ocorrencia_atolamento": "Atolou",
    "nivel_risco": "Risco",
}


@st.cache_data
def carregar_dados() -> pd.DataFrame | None:
    if not os.path.exists(DATA_PATH):
        return None
    return pd.read_csv(DATA_PATH)


df = carregar_dados()

titulo, exportar = st.columns([5, 1], vertical_alignment="bottom")
with titulo:
    ui.cabecalho(
        "Histórico de operações",
        "Todas as operações avaliadas pelo modelo, com os fatores informados e o nível de risco atribuído.",
    )

if df is None:
    ui.estado_vazio(
        "history",
        "Ainda não há operações registradas",
        "Esta página lê <code>data/dataset_agrorisk.csv</code>. Gere o dataset e volte aqui.",
        comando="python python/gerador_dataset.py",
    )
    st.stop()

with ui.cartao("filtros"):
    col1, col2, col3, col4 = st.columns([1.3, 1.1, 1.1, 1])
    equipamentos = sorted(df["equipamento"].unique().tolist())
    solos = sorted(df["tipo_solo"].unique().tolist())
    filtro_equipamento = col1.multiselect("Equipamento", equipamentos, default=equipamentos)
    filtro_risco = col2.multiselect("Nível de risco", ORDEM, default=ORDEM, format_func=ui.NOMES_RISCO.get)
    filtro_solo = col3.multiselect("Tipo de solo", solos, default=solos, format_func=str.capitalize)
    filtro_umidade = col4.slider("Umidade mínima do solo (%)", 0, 100, 0)

df_filtrado = df[
    (df["equipamento"].isin(filtro_equipamento))
    & (df["nivel_risco"].isin(filtro_risco))
    & (df["tipo_solo"].isin(filtro_solo))
    & (df["umidade_solo"] >= filtro_umidade)
]

with exportar:
    st.download_button(
        "Baixar CSV",
        data=df_filtrado.to_csv(index=False).encode("utf-8"),
        file_name="historico_agrorisk_filtrado.csv",
        mime="text/csv",
        icon=":material/download:",
        width="stretch",
    )

if df_filtrado.empty:
    st.info(
        "**Nenhuma operação com esses filtros.** Amplie a seleção ou reduza a umidade mínima.",
        icon=":material/filter_alt_off:",
    )
    st.stop()

total = len(df_filtrado)
qtd_alto = int((df_filtrado["nivel_risco"] == "ALTO").sum())
k1, k2, k3, k4 = st.columns(4)
k1.metric("Operações", total, f"de {len(df)} no histórico", delta_color="off", delta_arrow="off", border=True)
k2.metric("Risco alto", qtd_alto, f"{qtd_alto / total * 100:.0f}% do filtrado", delta_color="off",
          delta_arrow="off", border=True)
k3.metric("Chuva média 72h", f"{df_filtrado['chuva_72h'].mean():.1f} mm", border=True)
k4.metric("Umidade média", f"{df_filtrado['umidade_solo'].mean():.1f}%", border=True)

with ui.cartao("registros"):
    st.subheader("Operações")
    tabela = df_filtrado.copy()
    tabela["nivel_risco"] = tabela["nivel_risco"].map(ui.NOMES_RISCO).fillna(tabela["nivel_risco"])
    tabela["tipo_solo"] = tabela["tipo_solo"].astype(str).str.capitalize()
    tabela["tipo_pneu"] = tabela["tipo_pneu"].map(NOMES_PNEU).fillna(tabela["tipo_pneu"])
    if "ocorrencia_atolamento" in tabela.columns:
        tabela["ocorrencia_atolamento"] = tabela["ocorrencia_atolamento"].map({1: "Sim", 0: "Não"})
    tabela = tabela.rename(columns=COLUNAS)
    st.dataframe(tabela, hide_index=True, width="stretch", height=420)
    st.caption(f"{total} operação(ões). O risco é a classificação do modelo; \"Atolou\" é o que aconteceu de fato.")
