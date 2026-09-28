import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ============================================================
# CONFIGURAÇÃO
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]
ARQUIVO_AGREGADO = BASE_DIR / "data" / "agregados" / "agregados_detalhados.csv"


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================

def carregar_dados():
    """Carrega os dados agregados por equipamento."""
    if not ARQUIVO_AGREGADO.exists():
        st.error(
            "Arquivo de dados não encontrado: "
            f"{ARQUIVO_AGREGADO}"
        )
        return pd.DataFrame()

    try:
        df = pd.read_csv(ARQUIVO_AGREGADO)
    except Exception as erro:
        st.error(f"Erro ao carregar os dados: {erro}")
        return pd.DataFrame()

    return df


def classificar_risco(score):
    """Classifica o score conforme os critérios oficiais do AgroRisk."""
    if score <= 30:
        return "BAIXO"
    elif score <= 70:
        return "MÉDIO"
    return "ALTO"


def estilo_score(score):
    """Retorna a cor visual correspondente ao nível de risco."""
    if score <= 30:
        return "green"
    elif score <= 70:
        return "orange"
    return "red"


# ============================================================
# PÁGINA
# ============================================================

st.title("📊 Tendências por Equipamento e Frota")

st.caption(
    "Análise consolidada dos scores de risco por tipo de equipamento."
)

df = carregar_dados()

if df.empty:
    st.warning("Não existem dados disponíveis para exibir.")
    st.stop()


# ============================================================
# PREPARAÇÃO DOS DADOS
# ============================================================

df["nivel_risco"] = df["score_medio"].apply(classificar_risco)

equipamentos_disponiveis = sorted(
    df["equipamento"].dropna().unique().tolist()
)


# ============================================================
# FILTROS
# ============================================================

col_filtro1, col_filtro2 = st.columns(2)

with col_filtro1:
    equipamentos_selecionados = st.multiselect(
        "Tipo de equipamento",
        options=equipamentos_disponiveis,
        default=equipamentos_disponiveis,
    )

with col_filtro2:
    faixas_selecionadas = st.multiselect(
        "Faixa de risco",
        options=["BAIXO", "MÉDIO", "ALTO"],
        default=["BAIXO", "MÉDIO", "ALTO"],
    )


df_filtrado = df[
    df["equipamento"].isin(equipamentos_selecionados)
    & df["nivel_risco"].isin(faixas_selecionadas)
].copy()


if df_filtrado.empty:
    st.warning("Nenhum dado encontrado para os filtros selecionados.")
    st.stop()


# ============================================================
# RESUMO POR EQUIPAMENTO
# ============================================================

resumo = (
    df_filtrado.groupby("equipamento", as_index=False)
    .agg(
        total_operacoes=("qtd_operacoes", "sum"),
        score_medio=("score_medio", "mean"),
    )
)

resumo["nivel_risco"] = resumo["score_medio"].apply(classificar_risco)


# ============================================================
# KPIs
# ============================================================

total_operacoes = int(resumo["total_operacoes"].sum())

score_medio_geral = (
    (resumo["score_medio"] * resumo["total_operacoes"]).sum()
    / resumo["total_operacoes"].sum()
)

alertas_criticos = int(
    df_filtrado.loc[
        df_filtrado["nivel_risco"] == "ALTO",
        "qtd_operacoes",
    ].sum()
)

equipamento_maior_risco = (
    resumo.sort_values("score_medio", ascending=False)
    .iloc[0]["equipamento"]
)


kpi1, kpi2, kpi3, kpi4 = st.columns(4)

with kpi1:
    st.metric(
        "Total de operações",
        f"{total_operacoes:,}".replace(",", "."),
    )

with kpi2:
    st.metric(
        "Alertas críticos",
        f"{alertas_criticos:,}".replace(",", "."),
    )

with kpi3:
    st.metric(
        "Score médio",
        f"{score_medio_geral:.1f}",
    )

with kpi4:
    st.metric(
        "Maior risco",
        equipamento_maior_risco,
    )


st.divider()


# ============================================================
# GRÁFICO DE BARRAS — SCORE MÉDIO
# ============================================================

st.subheader("📈 Score médio por equipamento")

fig_barras = px.bar(
    resumo,
    x="equipamento",
    y="score_medio",
    color="nivel_risco",
    text="score_medio",
    category_orders={
        "nivel_risco": ["BAIXO", "MÉDIO", "ALTO"]
    },
    color_discrete_map={
        "BAIXO": "#2E7D32",
        "MÉDIO": "#F9A825",
        "ALTO": "#C62828",
    },
)

fig_barras.update_traces(
    texttemplate="%{text:.1f}",
    textposition="outside",
)

fig_barras.update_layout(
    xaxis_title="Equipamento",
    yaxis_title="Score médio",
    yaxis=dict(range=[0, 100]),
    legend_title="Nível de risco",
)

st.plotly_chart(
    fig_barras,
    use_container_width=True,
)


# ============================================================
# DISTRIBUIÇÃO DE RISCO
# ============================================================

st.subheader("🍩 Distribuição de risco por frota")

distribuicao = (
    df_filtrado.groupby("nivel_risco", as_index=False)
    .agg(
        operacoes=("qtd_operacoes", "sum")
    )
)

distribuicao["percentual"] = (
    distribuicao["operacoes"]
    / distribuicao["operacoes"].sum()
    * 100
)

fig_donut = px.pie(
    distribuicao,
    names="nivel_risco",
    values="operacoes",
    hole=0.55,
    color="nivel_risco",
    color_discrete_map={
        "BAIXO": "#2E7D32",
        "MÉDIO": "#F9A825",
        "ALTO": "#C62828",
    },
)

fig_donut.update_traces(
    texttemplate="%{label}<br>%{percent}",
    textposition="inside",
)

st.plotly_chart(
    fig_donut,
    use_container_width=True,
)


# ============================================================
# TOP 5 EQUIPAMENTOS / CENÁRIOS DE MAIOR RISCO
# ============================================================

st.subheader("🔴 Top 5 cenários de maior risco")

top5 = (
    df_filtrado[df_filtrado["nivel_risco"] == "ALTO"]
    .sort_values(
        ["score_medio", "qtd_operacoes"],
        ascending=[False, False],
    )
    .head(5)
    .copy()
)

if top5.empty:
    st.info("Nenhum cenário ALTO encontrado nos filtros selecionados.")
else:
    top5["score_medio"] = top5["score_medio"].round(1)

    tabela_top5 = top5[
        [
            "equipamento",
            "tipo_solo",
            "faixa_score",
            "qtd_operacoes",
            "score_medio",
        ]
    ].rename(
        columns={
            "equipamento": "Equipamento",
            "tipo_solo": "Tipo de solo",
            "faixa_score": "Faixa de risco",
            "qtd_operacoes": "Operações",
            "score_medio": "Score médio",
        }
    )

    st.dataframe(
        tabela_top5,
        use_container_width=True,
        hide_index=True,
    )


# ============================================================
# DETALHAMENTO
# ============================================================

with st.expander("🔎 Ver dados detalhados"):
    tabela_detalhada = df_filtrado.copy()

    tabela_detalhada["score_medio"] = (
        tabela_detalhada["score_medio"].round(1)
    )

    st.dataframe(
        tabela_detalhada,
        use_container_width=True,
        hide_index=True,
    )


# ============================================================
# RODAPÉ
# ============================================================

st.divider()

st.caption(
    "AgroRisk AI · Challenge FIAP/Sompo · Sprint 4 · 2026"
)