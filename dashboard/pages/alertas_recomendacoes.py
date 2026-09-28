from __future__ import annotations

import re
from pathlib import Path
from typing import Optional

import pandas as pd
import streamlit as st

try:
    from fpdf import FPDF
except ImportError:  # PDF is optional; HTML print fallback is provided.
    FPDF = None


BASE_DIR = Path(__file__).resolve().parents[2]
AGREGADOS_DIR = BASE_DIR / "data" / "agregados"
SQL_INSERTS = BASE_DIR / "sql" / "inserts_dados.sql"

RECOMENDACOES = {
    "ALTO": "Suspender operação",
    "MEDIO": "Proceder com cautela + ajuste de rota",
    "BAIXO": "Operação normal",
}


def _normalizar_nivel(valor: object) -> str:
    texto = str(valor).strip().upper()
    if texto in {"MEDIUM", "MÉDIO", "MEDIO"}:
        return "MEDIO"
    if texto in {"HIGH", "ALTO"}:
        return "ALTO"
    return "BAIXO"


def _extrair_sql_alertas() -> pd.DataFrame:
    """Lê a carga real de ALERTAS do SQL quando não há CSV/Oracle disponível."""
    if not SQL_INSERTS.exists():
        return pd.DataFrame()

    texto = SQL_INSERTS.read_text(encoding="utf-8", errors="ignore")
    padrao = re.compile(
        r"INSERT\s+INTO\s+ALERTAS\s*\(ID_OPERACAO,\s*EQUIPAMENTO,\s*NIVEL_RISCO,\s*SCORE_RISCO,\s*"
        r"PROB_ALTO,\s*PROB_MEDIO,\s*PROB_BAIXO,\s*MENSAGEM_ALERTA\)\s*VALUES\s*"
        r"\(\s*(\d+)\s*,\s*'([^']*)'\s*,\s*'([^']*)'\s*,\s*([-+]?\d+(?:\.\d+)?)\s*,\s*"
        r"([-+]?\d+(?:\.\d+)?)\s*,\s*([-+]?\d+(?:\.\d+)?)\s*,\s*([-+]?\d+(?:\.\d+)?)\s*,\s*'((?:''|[^'])*)'\s*\)\s*;",
        re.IGNORECASE,
    )

    rows = []
    for match in padrao.finditer(texto):
        id_operacao, equipamento, nivel, score, p_alto, p_medio, p_baixo, mensagem = match.groups()
        rows.append(
            {
                "id_operacao": int(id_operacao),
                "equipamento": equipamento,
                "nivel": _normalizar_nivel(nivel),
                "score": float(score),
                "prob_alto": float(p_alto),
                "prob_medio": float(p_medio),
                "prob_baixo": float(p_baixo),
                "mensagem": mensagem.replace("''", "'"),
                "data": "Não registrada na carga histórica",
                "local": "Não informado",
            }
        )

    return pd.DataFrame(rows)


def _carregar_alertas() -> tuple[pd.DataFrame, str]:
    """Prioriza fonte tabular real e usa a carga SQL como fallback."""
    candidatos = [
        AGREGADOS_DIR / "alertas.csv",
        BASE_DIR / "data" / "alertas.csv",
        BASE_DIR / "data" / "alertas_recomendacoes.csv",
    ]

    for caminho in candidatos:
        if not caminho.exists():
            continue
        df = pd.read_csv(caminho)
        renomear = {
            "ID_OPERACAO": "id_operacao",
            "id": "id_operacao",
            "EQUIPAMENTO": "equipamento",
            "NIVEL_RISCO": "nivel",
            "classificacao": "nivel",
            "SCORE_RISCO": "score",
            "score_risco": "score",
            "MENSAGEM_ALERTA": "mensagem",
            "recomendacao": "mensagem",
            "DATA_ALERTA": "data",
            "data_alerta": "data",
            "DATA_ANALISE": "data",
            "data_analise": "data",
            "REGIAO": "local",
            "regiao": "local",
            "cidade_gleba": "local",
        }
        df = df.rename(columns=renomear)
        for coluna in ["id_operacao", "equipamento", "nivel", "score", "mensagem", "data", "local"]:
            if coluna not in df.columns:
                df[coluna] = None
        df["nivel"] = df["nivel"].map(_normalizar_nivel)
        df["score"] = pd.to_numeric(df["score"], errors="coerce")
        df["mensagem"] = df["nivel"].map(RECOMENDACOES).fillna(df["mensagem"])
        return df, str(caminho.relative_to(BASE_DIR))

    df = _extrair_sql_alertas()
    if not df.empty:
        return df, "sql/inserts_dados.sql (carga histórica real)"

    return pd.DataFrame(), "Nenhuma fonte de alertas encontrada"


def _gerar_pdf(df: pd.DataFrame) -> Optional[bytes]:
    if FPDF is None:
        return None

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "AgroRisk AI - Alertas Preventivos", ln=True)
    pdf.set_font("Arial", "", 9)
    pdf.cell(0, 7, "Challenge FIAP/Sompo - Sprint 4", ln=True)
    pdf.ln(4)

    for _, row in df.iterrows():
        pdf.set_font("Arial", "B", 10)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(0, 6, f"Operação {row.get('id_operacao', '')} | {row.get('equipamento', '')} | {row.get('nivel', '')} | Score: {row.get('score', '')}")
        pdf.set_font("Arial", "", 9)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(0, 5, f"Data: {row.get('data', 'Não informada')} | Local: {row.get('local', 'Não informado')}")
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(0, 5, f"Recomendação: {RECOMENDACOES.get(row.get('nivel'), 'Avaliar condições')}")
        pdf.ln(2)

    return bytes(pdf.output())


st.set_page_config(page_title="Alertas Preventivos", page_icon="🚨", layout="wide")

st.title("🚨 Alertas Preventivos e Recomendações")
st.write("Consulte os alertas de maior risco e as recomendações operacionais associadas.")

alertas, fonte = _carregar_alertas()

if alertas.empty:
    st.warning("Nenhuma fonte de alertas disponível para esta instalação.")
    st.caption("A página não cria alertas fictícios.")
    st.stop()

alertas["nivel"] = alertas["nivel"].map(_normalizar_nivel)
alto = alertas[alertas["nivel"] == "ALTO"].copy()
alto = alto.sort_values(["score", "id_operacao"], ascending=[False, False]).head(20)

if alto.empty:
    st.info("Não existem registros classificados como ALTO na fonte disponível.")
    st.stop()

c1, c2, c3 = st.columns(3)
with c1:
    st.metric("Alertas ALTO", len(alto))
with c2:
    st.metric("Maior score", f"{alto['score'].max():.1f}")
with c3:
    st.metric("Score médio", f"{alto['score'].mean():.1f}")

st.subheader("20 alertas ALTO — maior criticidade")

exibicao = alto[["id_operacao", "equipamento", "data", "local", "score", "nivel"]].copy()
exibicao.columns = ["Operação", "Equipamento", "Data", "Cidade/Gleba", "Score", "Nível"]
st.dataframe(exibicao, use_container_width=True, hide_index=True)

st.subheader("Recomendações preventivas")
for _, row in alto.iterrows():
    with st.container(border=True):
        col1, col2 = st.columns([1, 3])
        with col1:
            st.metric(f"Operação {int(row['id_operacao'])}", f"{row['score']:.1f}")
            st.caption(str(row["equipamento"]))
        with col2:
            st.error(f"**ALTO:** {RECOMENDACOES['ALTO']}")
            st.write("Avaliar a condição operacional antes de qualquer retomada.")

st.subheader("Exportação")
col_csv, col_pdf = st.columns(2)
with col_csv:
    csv_bytes = alto.assign(recomendacao=alto["nivel"].map(RECOMENDACOES)).to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "⬇️ Exportar CSV",
        data=csv_bytes,
        file_name="alertas_preventivos.csv",
        mime="text/csv",
        use_container_width=True,
    )
with col_pdf:
    pdf_bytes = _gerar_pdf(alto)
    if pdf_bytes:
        st.download_button(
            "⬇️ Exportar PDF",
            data=pdf_bytes,
            file_name="alertas_preventivos.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
    else:
        st.info("PDF indisponível: instale `fpdf` no ambiente do dashboard.")

st.caption(f"Fonte: {fonte}")
st.caption("AgroRisk AI · Challenge FIAP/Sompo · Sprint 4 · 2026")
