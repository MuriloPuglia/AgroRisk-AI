# -*- coding: utf-8 -*-
"""Tendências por equipamento: score médio e distribuição de risco de cada frota."""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard import ui

BASE_DIR = Path(__file__).resolve().parents[2]
ARQUIVO_AGREGADO = BASE_DIR / "data" / "agregados" / "agregados_detalhados.csv"

ORDEM = ["BAIXO", "MEDIO", "ALTO"]
CORES = {ui.NOMES_RISCO[n]: ui.CORES_RISCO[n] for n in ORDEM}


def carregar_dados() -> pd.DataFrame | None:
    """Agregados por equipamento, ou None quando o ETL ainda não rodou."""
    if not ARQUIVO_AGREGADO.exists():
        return None
    try:
        return pd.read_csv(ARQUIVO_AGREGADO)
    except Exception:
        return None


def classificar_risco(score: float) -> str:
    """Mesmo corte do restante do sistema: até 30 baixo, até 70 médio."""
    if score <= 30:
        return "BAIXO"
    if score <= 70:
        return "MEDIO"
    return "ALTO"


ui.cabecalho(
    "Tendências por equipamento",
    "Score médio e distribuição de risco de tratores, colheitadeiras e pulverizadores.",
)

df = carregar_dados()

if df is None:
    with ui.cartao("sem-dados"):
        ui.estado_vazio(
            "agriculture",
            "Ainda não há relatório por equipamento",
            "Esta página lê os agregados gerados pelo pipeline de dados "
            "(<code>data/agregados/agregados_detalhados.csv</code>). Rode o comando abaixo uma vez e volte aqui.",
            comando="python data/pipeline/etl_agregacao.py",
        )
    st.stop()

df["nivel_risco"] = df["score_medio"].apply(classificar_risco)
equipamentos_disponiveis = sorted(df["equipamento"].dropna().unique().tolist())

with ui.cartao("filtros"):
    col_filtro1, col_filtro2 = st.columns(2)
    equipamentos_selecionados = col_filtro1.multiselect(
        "Equipamento", options=equipamentos_disponiveis, default=equipamentos_disponiveis,
    )
    faixas_selecionadas = col_filtro2.multiselect(
        "Nível de risco", options=ORDEM, default=ORDEM, format_func=ui.NOMES_RISCO.get,
    )

df_filtrado = df[
    df["equipamento"].isin(equipamentos_selecionados)
    & df["nivel_risco"].isin(faixas_selecionadas)
].copy()

if df_filtrado.empty:
    st.info(
        "**Nenhum dado com esses filtros.** Inclua mais equipamentos ou níveis de risco.",
        icon=":material/filter_alt_off:",
    )
    st.stop()

resumo = (
    df_filtrado.groupby("equipamento", as_index=False)
    .agg(total_operacoes=("qtd_operacoes", "sum"), score_medio=("score_medio", "mean"))
)
resumo["nivel_risco"] = resumo["score_medio"].apply(classificar_risco)
resumo["Nível"] = resumo["nivel_risco"].map(ui.NOMES_RISCO)

total_operacoes = int(resumo["total_operacoes"].sum())
score_medio_geral = (resumo["score_medio"] * resumo["total_operacoes"]).sum() / resumo["total_operacoes"].sum()
alertas_criticos = int(df_filtrado.loc[df_filtrado["nivel_risco"] == "ALTO", "qtd_operacoes"].sum())
equipamento_maior_risco = resumo.sort_values("score_medio", ascending=False).iloc[0]["equipamento"]

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("Operações", f"{total_operacoes:,}".replace(",", "."), border=True)
kpi2.metric("Em risco alto", f"{alertas_criticos:,}".replace(",", "."), border=True)
kpi3.metric("Score médio", f"{score_medio_geral:.1f}", border=True)
kpi4.metric("Maior risco", equipamento_maior_risco, border=True)

col_barras, col_rosca = st.columns([3, 2])

with col_barras, ui.cartao("score-equipamento"):
    st.subheader("Score médio por equipamento")
    fig_barras = px.bar(
        resumo, x="equipamento", y="score_medio", color="Nível", text="score_medio",
        category_orders={"Nível": [ui.NOMES_RISCO[n] for n in ORDEM]},
        color_discrete_map=CORES,
    )
    fig_barras.update_traces(texttemplate="%{text:.1f}", textposition="outside")
    fig_barras.update_layout(xaxis_title="", yaxis_title="Score médio", yaxis=dict(range=[0, 100]))
    st.plotly_chart(ui.estilizar_plotly(fig_barras), width="stretch")

with col_rosca, ui.cartao("distribuicao"):
    st.subheader("Distribuição de risco")
    distribuicao = df_filtrado.groupby("nivel_risco", as_index=False).agg(operacoes=("qtd_operacoes", "sum"))
    distribuicao["Nível"] = distribuicao["nivel_risco"].map(ui.NOMES_RISCO)
    fig_rosca = px.pie(
        distribuicao, names="Nível", values="operacoes", hole=0.6,
        color="Nível", color_discrete_map=CORES,
    )
    fig_rosca.update_traces(texttemplate="%{label}<br>%{percent}", textposition="inside")
    fig_rosca.update_layout(showlegend=False)
    st.plotly_chart(ui.estilizar_plotly(fig_rosca), width="stretch")

with ui.cartao("top5"):
    st.subheader("Os 5 cenários de maior risco")
    top5 = (
        df_filtrado[df_filtrado["nivel_risco"] == "ALTO"]
        .sort_values(["score_medio", "qtd_operacoes"], ascending=[False, False])
        .head(5)
        .copy()
    )
    if top5.empty:
        st.caption("Nenhum cenário de risco alto com os filtros atuais.")
    else:
        top5["score_medio"] = top5["score_medio"].round(1)
        st.dataframe(
            top5[["equipamento", "tipo_solo", "faixa_score", "qtd_operacoes", "score_medio"]].rename(
                columns={
                    "equipamento": "Equipamento",
                    "tipo_solo": "Tipo de solo",
                    "faixa_score": "Faixa de risco",
                    "qtd_operacoes": "Operações",
                    "score_medio": "Score médio",
                }
            ),
            hide_index=True,
            width="stretch",
        )

with st.expander("Dados detalhados"):
    detalhada = df_filtrado.copy()
    detalhada["score_medio"] = detalhada["score_medio"].round(1)
    st.dataframe(detalhada, hide_index=True, width="stretch")

st.caption(f"Fonte: {ARQUIVO_AGREGADO.relative_to(BASE_DIR).as_posix()}")
