# -*- coding: utf-8 -*-
"""Alertas de risco alto e as recomendações para cada operação."""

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
from dashboard import ui
from dashboard.auth import criar_token_api
from security.rbac.roles import Permissao, papeis_tem_permissao

try:
    from fpdf import FPDF
except ImportError:  # O PDF é opcional; sem fpdf o botão some e o CSV continua.
    FPDF = None


AGREGADOS_DIR = BASE_DIR / "data" / "agregados"
SQL_INSERTS = BASE_DIR / "sql" / "inserts_dados.sql"

RECOMENDACOES = {
    "ALTO": "Suspender operação",
    "MEDIO": "Proceder com cautela + ajuste de rota",
    "BAIXO": "Operação normal",
}


def _normalizar_nivel(valor: object) -> str:
    return ui.normalizar_nivel(valor)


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
                "data": "Sem data na carga histórica",
                "local": "Não informada",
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


# ─── Página ────────────────────────────────────────────────────────────────────

usuario = ui.usuario_atual()

if not papeis_tem_permissao(usuario["papeis"], Permissao.ACESSAR_DASHBOARD):
    ui.cabecalho("Alertas e recomendações")
    st.error("Seu perfil não pode ver os alertas.", icon=":material/lock:")
    st.stop()

alertas, fonte = _carregar_alertas_api(usuario)
api_disponivel = alertas is not None
if not api_disponivel:
    alertas, fonte_local = _carregar_alertas()
    fonte = f"{fonte_local} · modo local, somente leitura"
    for coluna in ("id_alerta", "reconhecido", "reconhecido_por", "reconhecido_em"):
        alertas[coluna] = None

titulo, exportar_csv, exportar_pdf = st.columns([4, 1, 1], vertical_alignment="bottom")
with titulo:
    ui.cabecalho(
        "Alertas e recomendações",
        "Operações classificadas como risco alto, da mais crítica para a menos. "
        "Reconheça cada uma depois de agir.",
    )

if not api_disponivel:
    st.info(
        "**API ou banco Oracle indisponível.** Você está vendo os alertas gravados localmente. "
        "O reconhecimento volta a funcionar quando a conexão for restabelecida.",
        icon=":material/database_off:",
    )

if alertas.empty:
    ui.estado_vazio(
        "notifications_off",
        "Nenhum alerta encontrado",
        "Não há alertas na API nem nas fontes locais desta instalação. "
        "Esta página não cria alertas fictícios.",
    )
    st.stop()

alertas["nivel"] = alertas["nivel"].map(_normalizar_nivel)
alto = alertas[alertas["nivel"] == "ALTO"].copy()
alto = alto.sort_values(["score", "id_operacao"], ascending=[False, False]).head(20)

if alto.empty:
    ui.estado_vazio(
        "verified",
        "Nenhuma operação em risco alto",
        "A fonte disponível não tem operações classificadas como risco alto. Bom sinal.",
    )
    st.stop()

with exportar_csv:
    csv_bytes = alto.assign(recomendacao=alto["nivel"].map(RECOMENDACOES)).to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "CSV", data=csv_bytes, file_name="alertas_preventivos.csv", mime="text/csv",
        icon=":material/download:", width="stretch",
    )
with exportar_pdf:
    pdf_bytes = _gerar_pdf(alto)
    if pdf_bytes:
        st.download_button(
            "PDF", data=pdf_bytes, file_name="alertas_preventivos.pdf", mime="application/pdf",
            icon=":material/picture_as_pdf:", width="stretch",
        )

reconhecidos = int(alto["reconhecido"].fillna(False).astype(bool).sum()) if api_disponivel else 0
maior = alto.iloc[0]
c1, c2, c3 = st.columns(3)
c1.metric(
    "Alertas de risco alto", len(alto),
    f"{reconhecidos} reconhecido(s)" if api_disponivel else "reconhecimento offline",
    delta_color="off", delta_arrow="off", border=True,
)
c2.metric(
    "Maior score", f"{alto['score'].max():.1f}",
    f"operação {int(maior['id_operacao'])} · {maior['equipamento']}",
    delta_color="off", delta_arrow="off", border=True,
)
c3.metric("Score médio", f"{alto['score'].mean():.1f}", "entre os alertas abertos",
          delta_color="off", delta_arrow="off", border=True)

with ui.cartao("lista-alertas"):
    st.subheader(f"{len(alto)} alertas, do mais crítico para o menos")
    exibicao = pd.DataFrame({
        "Operação": alto["id_operacao"].astype(int),
        "Equipamento": alto["equipamento"],
        "Data": alto["data"].fillna("Sem data"),
        "Cidade ou gleba": alto["local"].fillna("Não informada"),
        "Score": alto["score"],
        "Nível": alto["nivel"].map(ui.NOMES_RISCO),
    })
    if api_disponivel:
        exibicao["Reconhecido"] = alto["reconhecido"].map({True: "Sim", False: "Não"}).fillna("Não")
        exibicao["Por"] = alto["reconhecido_por"].fillna("")
        exibicao["Em"] = alto["reconhecido_em"].fillna("")
    st.dataframe(
        exibicao,
        hide_index=True,
        width="stretch",
        column_config={"Score": st.column_config.NumberColumn(format="%.1f")},
    )

gestor = "gestor" in {str(papel).strip().lower() for papel in usuario["papeis"]}
if gestor:
    with ui.cartao("reconhecimento"):
        st.subheader("Reconhecer alertas")
        if not api_disponivel:
            st.caption("Indisponível sem conexão com a API e o banco Oracle.")
        else:
            pendentes = 0
            for _, row in alto.iterrows():
                id_alerta = row.get("id_alerta")
                if pd.isna(id_alerta):
                    continue
                id_alerta = int(id_alerta)
                if row.get("reconhecido"):
                    continue
                pendentes += 1
                texto, acao = st.columns([4, 1], vertical_alignment="center")
                texto.markdown(
                    f"**Operação {int(row['id_operacao'])}** · {row['equipamento']} · score {row['score']:.1f}"
                )
                if acao.button("Reconhecer", key=f"reconhecer_{id_alerta}", icon=":material/check:", width="stretch"):
                    token = criar_token_api(usuario, papel_requerido="gestor")
                    try:
                        resposta = requests.patch(
                            f"{settings.api_base_url.rstrip('/')}/api/v1/alertas/{id_alerta}/reconhecimento",
                            headers={"Authorization": f"Bearer {token}"},
                            timeout=5,
                        )
                        resposta.raise_for_status()
                    except requests.RequestException as erro:
                        st.error(f"Não consegui reconhecer o alerta {id_alerta}: {erro}", icon=":material/error:")
                    else:
                        st.toast(f"Alerta {id_alerta} reconhecido.", icon=":material/check_circle:")
                        st.rerun()
            if not pendentes:
                st.success("Todos os alertas abertos já foram reconhecidos.", icon=":material/task_alt:")

st.subheader("Recomendações para os 3 mais críticos")
for coluna, (_, row) in zip(st.columns(3), alto.head(3).iterrows()):
    with coluna, ui.cartao(f"recomendacao-{int(row['id_operacao'])}"):
        cabeca, score = st.columns([3, 1], vertical_alignment="center")
        cabeca.caption(f"Operação {int(row['id_operacao'])} · {row['equipamento']}")
        score.markdown(f":red[**{row['score']:.1f}**]")
        st.markdown(f"**{RECOMENDACOES['ALTO']}**")
        mensagem = row.get("mensagem")
        st.caption(
            str(mensagem) if isinstance(mensagem, str) and mensagem.strip() and mensagem != RECOMENDACOES["ALTO"]
            else "Avalie a condição do terreno antes de qualquer retomada."
        )

st.caption(f"Fonte: {fonte}")
