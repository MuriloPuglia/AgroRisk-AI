from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Optional

import pandas as pd
import requests
import streamlit as st

BASE_DIR = Path(__file__).resolve().parents[2]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from backend.config import settings
from dashboard.auth import criar_token_api, exigir_login, render_usuario_sidebar
from security.rbac.roles import Permissao, papeis_tem_permissao

try:
    from fpdf import FPDF
except ImportError:  # PDF is optional; HTML print fallback is provided.
    FPDF = None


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


def _carregar_alertas_api(usuario: dict) -> tuple[pd.DataFrame | None, str]:
    token = criar_token_api(usuario)
    if token is None:
        return None, "Sessão sem permissão para consultar alertas pela API"

    try:
        resposta = requests.get(
            f"{settings.api_base_url.rstrip('/')}/api/v1/alertas",
            params={"nivel_risco": "ALTO", "limite": 20},
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        resposta.raise_for_status()
    except requests.RequestException:
        return None, "API/Oracle indisponível"

    corpo = resposta.json()
    return pd.DataFrame(corpo.get("dados", [])), "API / Oracle"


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

authenticator, usuario = exigir_login()
render_usuario_sidebar(authenticator, usuario)

if not papeis_tem_permissao(usuario["papeis"], Permissao.ACESSAR_DASHBOARD):
    st.error("Seu perfil não tem permissão para acessar os alertas.")
    st.stop()

st.title("🚨 Alertas Preventivos e Recomendações")
st.write("Consulte os alertas de maior risco e as recomendações operacionais associadas.")

alertas, fonte = _carregar_alertas_api(usuario)
api_disponivel = alertas is not None
if not api_disponivel:
    alertas, fonte_local = _carregar_alertas()
    fonte = f"{fonte_local} · modo local somente leitura"
    st.info(
        "API/Oracle indisponível. Os dados locais são exibidos somente para consulta; "
        "o reconhecimento exige conexão com o banco."
    )
    for coluna in ("id_alerta", "reconhecido", "reconhecido_por", "reconhecido_em"):
        alertas[coluna] = None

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
if api_disponivel:
    exibicao["Reconhecido"] = alto["reconhecido"].map({True: "Sim", False: "Não"})
    exibicao["Reconhecido por"] = alto["reconhecido_por"].fillna("")
    exibicao["Reconhecido em"] = alto["reconhecido_em"].fillna("")
else:
    exibicao["Reconhecimento"] = "Indisponível offline"
st.dataframe(exibicao, use_container_width=True, hide_index=True)

gestor = "gestor" in {str(papel).strip().lower() for papel in usuario["papeis"]}
if gestor:
    st.subheader("Reconhecimento pelo gestor")
    if not api_disponivel:
        st.button("Marcar alerta como visto", disabled=True, key="reconhecer_indisponivel")
        st.caption("A ação fica indisponível sem conexão à API e ao Oracle.")
    else:
        for _, row in alto.iterrows():
            id_alerta = row.get("id_alerta")
            if pd.isna(id_alerta):
                continue
            id_alerta = int(id_alerta)
            if row.get("reconhecido"):
                st.caption(
                    f"Alerta {id_alerta} reconhecido por {row.get('reconhecido_por')} "
                    f"em {row.get('reconhecido_em')}."
                )
                continue
            if st.button("Marcar como visto", key=f"reconhecer_{id_alerta}"):
                token = criar_token_api(usuario, papel_requerido="gestor")
                try:
                    resposta = requests.patch(
                        f"{settings.api_base_url.rstrip('/')}/api/v1/alertas/{id_alerta}/reconhecimento",
                        headers={"Authorization": f"Bearer {token}"},
                        timeout=5,
                    )
                    resposta.raise_for_status()
                except requests.RequestException as erro:
                    st.error(f"Não foi possível reconhecer o alerta {id_alerta}: {erro}")
                else:
                    st.success(f"Alerta {id_alerta} reconhecido.")
                    st.rerun()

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
