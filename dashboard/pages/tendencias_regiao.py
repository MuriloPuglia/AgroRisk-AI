# -*- coding: utf-8 -*-
"""
Página 2 — Risco por Região e Gleba
AgroRisk-AI | Sprint 4

A página usa dados geográficos somente quando eles estão presentes na fonte.
Não atribui cidade/gleba artificialmente aos registros históricos.
"""

from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parents[2]
AGREGADOS_DIR = ROOT / "data" / "agregados"

CORES_RISCO = {
    "BAIXO": "#27ae60",
    "MEDIO": "#f39c12",
    "MÉDIO": "#f39c12",
    "ALTO": "#e74c3c",
    "CRITICO": "#e74c3c",
    "CRÍTICO": "#e74c3c",
}

RECOMENDACOES = {
    "ALTO": "Suspender operação e realizar inspeção das condições da gleba.",
    "MEDIO": "Proceder com cautela e considerar ajuste de rota/condições operacionais.",
    "MÉDIO": "Proceder com cautela e considerar ajuste de rota/condições operacionais.",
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
        return pd.DataFrame(), False, "Pasta data/agregados não encontrada."

    arquivos = sorted(AGREGADOS_DIR.glob("*.csv"))
    for arquivo in arquivos:
        try:
            df = _normalizar_colunas(pd.read_csv(arquivo))
        except Exception:
            continue

        colunas_geo = {"regiao", "cidade_gleba", "cidade"}
        if colunas_geo.intersection(df.columns):
            return df, True, arquivo.name

    return pd.DataFrame(), False, "Nenhum CSV de agregados contém região, cidade ou gleba."


def _score_numerico(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if "score_risco" in df.columns:
        df["score_risco"] = pd.to_numeric(df["score_risco"], errors="coerce")
    return df


def _nivel(score: float) -> str:
    if score > 70:
        return "ALTO"
    if score > 30:
        return "MEDIO"
    return "BAIXO"


st.title("🗺️ Risco por Região e Gleba")
st.markdown(
    "Acompanhe a distribuição do risco por localização e a evolução das áreas "
    "com maior exposição operacional."
)
st.divider()

df, possui_geo, fonte = carregar_fontes()

if not possui_geo:
    st.info(
        "**Dados geográficos não disponíveis para os registros históricos atuais.** "
        "A base atual não possui região, cidade ou gleba associada às operações. "
        "Por isso, esta página não atribui localidades artificialmente aos dados."
    )

    st.subheader("Estrutura geográfica disponível no projeto")
    st.markdown(
        "O projeto já possui suporte a `REGIAO`, `cidade_gleba` e coordenadas no "
        "fluxo de integração. Quando uma fonte histórica com esses campos estiver "
        "disponível, os filtros e análises desta página poderão utilizá-la diretamente."
    )

    st.warning(
        "**Heatmap, tendência diária por gleba e Top 3 glebas não podem ser "
        "calculados de forma válida com a base histórica atual.**"
    )

    # Mantém uma visão contextual que pode ser calculada com os dados atuais,
    # sem apresentá-la como análise geográfica.
    detalhado = AGREGADOS_DIR / "agregados_detalhados.csv"
    if detalhado.exists():
        try:
            contexto = pd.read_csv(detalhado)
            if "tipo_solo" in contexto.columns and "score_medio" in contexto.columns:
                contexto["score_medio"] = pd.to_numeric(contexto["score_medio"], errors="coerce")
                st.subheader("Contexto operacional por tipo de solo")
                solo = (
                    contexto.groupby("tipo_solo", as_index=False)
                    .agg(score_medio=("score_medio", "mean"), operacoes=("qtd_operacoes", "sum"))
                    .sort_values("score_medio", ascending=False)
                )
                solo["score_medio"] = solo["score_medio"].round(1)
                st.dataframe(solo, use_container_width=True, hide_index=True)
        except Exception:
            pass

    st.caption(f"Fonte consultada: {fonte}")
    st.caption("AgroRisk AI · Challenge FIAP/Sompo · Sprint 4 · 2026")
    st.stop()

# -----------------------------------------------------------------------------
# Fluxo executado somente quando existe uma fonte geográfica real.
# -----------------------------------------------------------------------------

df = _score_numerico(df)

with st.sidebar:
    st.subheader("Filtros")

    if "estado" in df.columns:
        estados = sorted(df["estado"].dropna().astype(str).unique())
        estado = st.selectbox("Estado", ["Todos"] + estados)
    else:
        estado = "Todos"

    if "cidade" in df.columns:
        cidades_base = df if estado == "Todos" or "estado" not in df.columns else df[df["estado"].astype(str) == estado]
        cidades = sorted(cidades_base["cidade"].dropna().astype(str).unique())
        cidade = st.selectbox("Cidade", ["Todas"] + cidades)
    elif "cidade_gleba" in df.columns:
        cidades = sorted(df["cidade_gleba"].dropna().astype(str).unique())
        cidade = st.selectbox("Cidade/Gleba", ["Todas"] + cidades)
    else:
        cidade = "Todas"

    if "tipo_solo" in df.columns:
        solos = sorted(df["tipo_solo"].dropna().astype(str).unique())
        solo = st.selectbox("Tipo de solo", ["Todos"] + solos)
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
    st.warning("Nenhum registro encontrado para os filtros selecionados.")
    st.stop()

if "score_risco" not in filtrado.columns:
    st.warning("A fonte geográfica encontrada não possui score de risco para esta análise.")
    st.stop()

# Heatmap-style table por cidade/gleba.
st.subheader("Risco por cidade/gleba")
coluna_local = "cidade" if "cidade" in filtrado.columns else "cidade_gleba"
resumo = (
    filtrado.groupby(coluna_local, dropna=False)
    .agg(score_medio=("score_risco", "mean"), operacoes=("score_risco", "size"))
    .reset_index()
)
resumo["score_medio"] = resumo["score_medio"].round(1)
resumo["nivel"] = resumo["score_medio"].apply(_nivel)

st.dataframe(
    resumo.style.map(
        lambda valor: f"background-color: {CORES_RISCO.get(_nivel(float(valor)), '')}; color: white; font-weight: bold"
        if isinstance(valor, (int, float)) and not pd.isna(valor) and valor == resumo["score_medio"].iloc[0]
        else "",
        subset=["score_medio"],
    ),
    use_container_width=True,
    hide_index=True,
)

# Tendência diária — somente quando a fonte possui data real.
if "data" in filtrado.columns:
    tendencia = filtrado.copy()
    tendencia["data"] = pd.to_datetime(tendencia["data"], errors="coerce")
    tendencia = tendencia.dropna(subset=["data", "score_risco"])
    if not tendencia.empty:
        corte = tendencia["data"].max() - pd.Timedelta(days=29)
        tendencia = tendencia[tendencia["data"] >= corte]
        diaria = tendencia.groupby(tendencia["data"].dt.date, as_index=False)["score_risco"].mean()
        diaria.columns = ["data", "score_medio"]
        st.subheader("Tendência diária — últimos 30 dias")
        fig = px.line(diaria, x="data", y="score_medio", markers=True)
        fig.update_yaxes(title="Score médio", range=[0, 100])
        fig.update_xaxes(title="Data")
        st.plotly_chart(fig, use_container_width=True)

# Top 3 localidades e recomendações.
top3 = resumo.sort_values("score_medio", ascending=False).head(3)
st.subheader("Top 3 áreas de maior risco")

for _, row in top3.iterrows():
    local = row[coluna_local]
    score = float(row["score_medio"])
    nivel = _nivel(score)
    with st.container(border=True):
        c1, c2 = st.columns([1, 3])
        with c1:
            st.metric(str(local), f"{score:.1f}", nivel)
        with c2:
            st.markdown(f"**Recomendação preventiva:** {RECOMENDACOES[nivel]}")
            st.caption(f"Operações consideradas: {int(row['operacoes'])}")

st.caption(f"Fonte geográfica: {fonte}")
st.caption("AgroRisk AI · Challenge FIAP/Sompo · Sprint 4 · 2026")
