# -*- coding: utf-8 -*-
"""
Risco por região e gleba.

A página usa dados geográficos somente quando eles estão presentes na fonte.
Não atribui cidade/gleba artificialmente aos registros históricos.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard import ui

ROOT = Path(__file__).resolve().parents[2]
AGREGADOS_DIR = ROOT / "data" / "agregados"

RECOMENDACOES = {
    "ALTO": "Suspender operação e realizar inspeção das condições da gleba.",
    "MEDIO": "Proceder com cautela e considerar ajuste de rota/condições operacionais.",
    "BAIXO": "Operação normal, mantendo o monitoramento dos sensores.",
}


def _normalizar_colunas(df: pd.DataFrame) -> pd.DataFrame:
    """Normaliza apenas nomes de colunas conhecidos, sem alterar os dados."""
    mapa = {}
    for coluna in df.columns:
        chave = str(coluna).strip().lower()
        mapa[chave] = coluna

    def encontrar(*nomes):
        for nome in nomes:
            if nome in mapa:
                return mapa[nome]
        return None

    renomear = {}
    pares = {
        "regiao": encontrar("regiao", "região"),
        "cidade_gleba": encontrar("cidade_gleba", "cidade/gleba", "cidade_gleba"),
        "cidade": encontrar("cidade"),
        "estado": encontrar("estado", "uf"),
        "tipo_solo": encontrar("tipo_solo", "solo"),
        "score_risco": encontrar("score_risco", "score", "score_medio"),
        "classificacao": encontrar("classificacao", "classificação", "nivel_risco", "faixa_score"),
        "data": encontrar("data_analise", "data_coleta", "data", "timestamp"),
        "equipamento": encontrar("equipamento"),
        "chuva_72h": encontrar("chuva_72h", "chuva_media"),
        "umidade_solo": encontrar("umidade_solo", "umidade_media"),
        "declividade": encontrar("declividade", "declividade_media"),
    }
    for destino, origem in pares.items():
        if origem and origem != destino:
            renomear[origem] = destino

    return df.rename(columns=renomear).copy()


@st.cache_data
def carregar_fontes() -> tuple[pd.DataFrame, bool, str]:
    """Localiza a primeira fonte de dados com dimensão geográfica real."""
    if not AGREGADOS_DIR.exists():
        return pd.DataFrame(), False, "pasta data/agregados não encontrada"

    for arquivo in sorted(AGREGADOS_DIR.glob("*.csv")):
        try:
            df = _normalizar_colunas(pd.read_csv(arquivo))
        except Exception:
            continue
        if {"regiao", "cidade_gleba", "cidade"}.intersection(df.columns):
            return df, True, arquivo.name

    return pd.DataFrame(), False, "nenhum CSV de agregados tem região, cidade ou gleba"


def _nivel(score: float) -> str:
    if score > 70:
        return "ALTO"
    if score > 30:
        return "MEDIO"
    return "BAIXO"


ui.cabecalho(
    "Risco por região e gleba",
    "Onde o risco se concentra, como ele evolui por gleba e quais áreas pedem atenção primeiro.",
)

df, possui_geo, fonte = carregar_fontes()

if not possui_geo:
    with ui.cartao("sem-geo"):
        ui.estado_vazio(
            "map",
            "As operações registradas ainda não têm localização",
            "O histórico atual não tem região, cidade ou gleba, e esta página não inventa localidades. "
            "O mapa e o ranking de glebas aparecem quando os agregados trouxerem "
            "<code>REGIAO</code> ou <code>cidade_gleba</code>.",
        )
        st.caption(f"Fonte consultada: {fonte}.")

    detalhado = AGREGADOS_DIR / "agregados_detalhados.csv"
    if detalhado.exists():
        try:
            contexto = pd.read_csv(detalhado)
            if {"tipo_solo", "score_medio", "qtd_operacoes"}.issubset(contexto.columns):
                contexto["score_medio"] = pd.to_numeric(contexto["score_medio"], errors="coerce")
                solo = (
                    contexto.groupby("tipo_solo", as_index=False)
                    .agg(score_medio=("score_medio", "mean"), operacoes=("qtd_operacoes", "sum"))
                    .sort_values("score_medio", ascending=False)
                )
                solo["score_medio"] = solo["score_medio"].round(1)
                solo["tipo_solo"] = solo["tipo_solo"].astype(str).str.capitalize()
                with ui.cartao("contexto-solo"):
                    st.subheader("Enquanto isso: risco por tipo de solo")
                    st.dataframe(
                        solo.rename(columns={"tipo_solo": "Tipo de solo", "score_medio": "Score médio",
                                             "operacoes": "Operações"}),
                        hide_index=True,
                        width="stretch",
                    )
        except Exception:
            pass
    st.stop()

# ─── Fluxo com fonte geográfica real ──────────────────────────────────────────

if "score_risco" in df.columns:
    df["score_risco"] = pd.to_numeric(df["score_risco"], errors="coerce")

with ui.cartao("filtros"):
    f1, f2, f3 = st.columns(3)
    if "estado" in df.columns:
        estado = f1.selectbox("Estado", ["Todos"] + sorted(df["estado"].dropna().astype(str).unique()))
    else:
        estado = "Todos"

    if "cidade" in df.columns:
        base = df if estado == "Todos" or "estado" not in df.columns else df[df["estado"].astype(str) == estado]
        cidade = f2.selectbox("Cidade", ["Todas"] + sorted(base["cidade"].dropna().astype(str).unique()))
    elif "cidade_gleba" in df.columns:
        cidade = f2.selectbox("Cidade ou gleba", ["Todas"] + sorted(df["cidade_gleba"].dropna().astype(str).unique()))
    else:
        cidade = "Todas"

    if "tipo_solo" in df.columns:
        solo = f3.selectbox("Tipo de solo", ["Todos"] + sorted(df["tipo_solo"].dropna().astype(str).unique()))
    else:
        solo = "Todos"

filtrado = df.copy()
if estado != "Todos" and "estado" in filtrado.columns:
    filtrado = filtrado[filtrado["estado"].astype(str) == estado]
if cidade != "Todas":
    coluna_cidade = "cidade" if "cidade" in filtrado.columns else "cidade_gleba"
    filtrado = filtrado[filtrado[coluna_cidade].astype(str) == cidade]
if solo != "Todos" and "tipo_solo" in filtrado.columns:
    filtrado = filtrado[filtrado["tipo_solo"].astype(str) == solo]

if filtrado.empty:
    st.info("**Nenhum registro com esses filtros.** Volte algum filtro para \"Todos\".",
            icon=":material/filter_alt_off:")
    st.stop()

if "score_risco" not in filtrado.columns:
    st.info("**A fonte geográfica não tem score de risco.** Sem ele não dá para comparar as áreas.",
            icon=":material/info:")
    st.stop()

coluna_local = "cidade" if "cidade" in filtrado.columns else "cidade_gleba"
resumo = (
    filtrado.groupby(coluna_local, dropna=False)
    .agg(score_medio=("score_risco", "mean"), operacoes=("score_risco", "size"))
    .reset_index()
)
resumo["score_medio"] = resumo["score_medio"].round(1)
resumo["nivel"] = resumo["score_medio"].apply(_nivel)

top3 = resumo.sort_values("score_medio", ascending=False).head(3)
st.subheader("As 3 áreas de maior risco")
for coluna, (_, row) in zip(st.columns(3), top3.iterrows()):
    nivel = _nivel(float(row["score_medio"]))
    with coluna, ui.cartao(f"area-{row[coluna_local]}"):
        st.metric(str(row[coluna_local]), f"{float(row['score_medio']):.1f}")
        ui.badge_risco(nivel)
        st.caption(f"{RECOMENDACOES[nivel]} Operações consideradas: {int(row['operacoes'])}.")

with ui.cartao("por-local"):
    st.subheader("Risco por cidade ou gleba")
    tabela = resumo.sort_values("score_medio", ascending=False).copy()
    tabela["nivel"] = tabela["nivel"].map(ui.NOMES_RISCO)
    st.dataframe(
        tabela.rename(columns={coluna_local: "Local", "score_medio": "Score médio",
                               "operacoes": "Operações", "nivel": "Nível"}),
        hide_index=True,
        width="stretch",
    )

if "data" in filtrado.columns:
    tendencia = filtrado.copy()
    tendencia["data"] = pd.to_datetime(tendencia["data"], errors="coerce")
    tendencia = tendencia.dropna(subset=["data", "score_risco"])
    if not tendencia.empty:
        corte = tendencia["data"].max() - pd.Timedelta(days=29)
        tendencia = tendencia[tendencia["data"] >= corte]
        diaria = tendencia.groupby(tendencia["data"].dt.date, as_index=False)["score_risco"].mean()
        diaria.columns = ["data", "score_medio"]
        with ui.cartao("tendencia"):
            st.subheader("Tendência diária nos últimos 30 dias")
            fig = px.line(diaria, x="data", y="score_medio", markers=True,
                          color_discrete_sequence=[ui.VERDE])
            fig.update_yaxes(title="Score médio", range=[0, 100])
            fig.update_xaxes(title="")
            st.plotly_chart(ui.estilizar_plotly(fig), width="stretch")

st.caption(f"Fonte geográfica: {fonte}")
