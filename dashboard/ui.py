# -*- coding: utf-8 -*-
"""
Componentes visuais do dashboard AgroRisk-AI.

Cores, tipografia e raios vêm de `.streamlit/config.toml`. Este módulo
cobre só o que o tema não alcança: o CSS de acabamento, cabeçalho de
página, chips de risco, estado vazio e o estilo dos gráficos.
"""

from __future__ import annotations

import html
import os
from typing import Iterable

import streamlit as st

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(RAIZ, "assets", "logo-agrorisk.svg")
LOGO_ICONE = os.path.join(RAIZ, "assets", "logo-agrorisk-icone.svg")

# Mesmos valores do config.toml, para gráficos e HTML.
VERDE = "#2E7D4F"
VERDE_ESCURO = "#1F3D2B"
TEXTO = "#16261C"
TEXTO_APOIO = "#5B6B5F"
BORDA = "#E3E8E0"
FUNDO = "#F6F8F4"

CORES_RISCO = {"ALTO": "#C62828", "MEDIO": "#E09B1A", "BAIXO": "#2E7D4F"}
NOMES_RISCO = {"ALTO": "Alto", "MEDIO": "Médio", "BAIXO": "Baixo"}
_BADGE_RISCO = {"ALTO": "red", "MEDIO": "orange", "BAIXO": "green"}

NOMES_PAPEL = {
    "admin": "Administrador",
    "gestor": "Gestor",
    "operador": "Operador",
    "analista": "Analista",
    "visitante": "Visitante",
}

_CSS = f"""
<style>
/* Menu lateral sempre aberto. */
[data-testid="stSidebarCollapseButton"] {{ display: none !important; }}

/* Rodapé do menu (usuário e Sair) encostado embaixo. */
[data-testid="stSidebarContent"] {{ display: flex; flex-direction: column; }}
[data-testid="stSidebarUserContent"] {{ margin-top: auto; padding-bottom: 1rem; }}

/* Títulos de grupo do menu. */
[data-testid="stNavSectionHeader"] {{
    font-size: 11px !important; font-weight: 600 !important;
    letter-spacing: .06em; text-transform: uppercase; color: #9DB5A5 !important;
}}

/* Área de conteúdo. */
/* Conteúdo em 100% da largura, com margens enxutas (pensado para monitor). */
.block-container {{
    max-width: 100% !important;
    padding: 1.75rem 2rem 2rem !important;
}}
h1 {{ font-size: 28px !important; line-height: 1.2 !important; }}
h2 {{ font-size: 20px !important; }}
h3 {{ font-size: 17px !important; }}

/* Métricas: rótulo pequeno em caixa alta, número grande. */
[data-testid="stMetric"] {{ background: #FFFFFF; }}
[data-testid="stMetricLabel"] p {{
    font-size: 12px !important; font-weight: 600 !important;
    letter-spacing: .04em; text-transform: uppercase; color: {TEXTO_APOIO} !important;
}}

/* Cartões (ui.cartao e formulários) em branco sobre o fundo. */
div[class*="st-key-cartao-"],
[data-testid="stForm"],
[data-testid="stExpander"] details {{ background: #FFFFFF; }}

.ar-descricao {{ color: {TEXTO_APOIO}; font-size: 15px; margin: -0.6rem 0 1.25rem; }}
.ar-rotulo {{
    font-size: 12px; font-weight: 600; letter-spacing: .04em;
    text-transform: uppercase; color: {TEXTO_APOIO}; margin: .25rem 0 .1rem;
}}

/* Usuário no rodapé do menu. */
.ar-usuario {{ display: flex; align-items: center; gap: 10px; padding: 12px 2px 10px;
    border-top: 1px solid rgba(255,255,255,.12); }}
.ar-avatar {{ width: 34px; height: 34px; border-radius: 50%; background: {VERDE}; color: #fff;
    display: inline-flex; align-items: center; justify-content: center;
    font-size: 13px; font-weight: 600; flex: 0 0 auto; }}
.ar-usuario-nome {{ font-size: 13px; font-weight: 500; color: #fff; line-height: 1.3; }}
.ar-usuario-papel {{ font-size: 12px; color: #9DB5A5; line-height: 1.3; }}

/* Estado vazio. */
.ar-vazio {{ display: flex; flex-direction: column; align-items: center; text-align: center;
    gap: 12px; padding: 36px 16px 8px; }}
.ar-vazio-icone {{ width: 64px; height: 64px; border-radius: 16px; background: #EEF2EC;
    display: inline-flex; align-items: center; justify-content: center; }}
.ar-vazio h2 {{ margin: 0; }}
.ar-vazio p {{ margin: 0; max-width: 560px; color: {TEXTO_APOIO}; font-size: 15px; line-height: 1.55; }}
</style>
"""

_CSS_LOGIN = f"""
<style>
[data-testid="stAppViewContainer"] {{
    background-color: #EEF3EC;
    background-image: radial-gradient(circle at 20% 15%, #DCE9DD 0, transparent 38%),
                      radial-gradient(circle at 85% 90%, #E2EDE2 0, transparent 40%);
}}
[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 8vh !important; }}
.st-key-cartao-login [class*="st-key-FormSubmitter"],
.st-key-cartao-login [class*="st-key-FormSubmitter"] > div,
[data-testid="stFormSubmitButton"] {{ width: 100% !important; }}
[data-testid="stBaseButton-secondaryFormSubmit"] {{
    width: 100%; min-height: 44px; margin-top: .25rem;
    background: {VERDE}; border-color: {VERDE}; color: #FFFFFF; font-weight: 600;
}}
[data-testid="stBaseButton-secondaryFormSubmit"]:hover {{
    background: #1E5E38; border-color: #1E5E38; color: #FFFFFF;
}}
.st-key-cartao-login {{ box-shadow: 0 10px 30px rgba(31,61,43,.08); padding: 1.25rem 1.5rem; }}
.ar-marca {{ display: flex; flex-direction: column; align-items: center; gap: 10px;
    text-align: center; margin-bottom: 1.25rem; }}
.ar-marca-nome {{ font-size: 22px; font-weight: 600; color: {TEXTO}; }}
.ar-marca-sub {{ font-size: 14px; color: {TEXTO_APOIO}; }}
.ar-rodape-login {{ text-align: center; font-size: 12px; color: {TEXTO_APOIO}; margin-top: 1rem; }}
[data-testid="stForm"] {{ border: 0; padding: 0; }}
</style>
"""


def aplicar_estilo() -> None:
    """Injeta o CSS de acabamento. Chamar uma vez por execução, no roteador."""
    st.html(_CSS)


def aplicar_estilo_login() -> None:
    st.html(_CSS_LOGIN)


def cabecalho(titulo: str, descricao: str | None = None) -> None:
    """Título da página e uma frase dizendo para que ela serve."""
    st.title(titulo)
    if descricao:
        st.html(f'<p class="ar-descricao">{html.escape(descricao)}</p>')


def cartao(nome: str):
    """
    Container com borda e fundo branco. `nome` precisa ser único na página:
    vira a classe `st-key-cartao-<nome>`, que é como o CSS acha o cartão.
    """
    return st.container(border=True, key=f"cartao-{nome}")


def rotulo(texto: str) -> None:
    """Rótulo de grupo dentro de um cartão (ex.: FATORES AMBIENTAIS)."""
    st.html(f'<div class="ar-rotulo">{html.escape(texto)}</div>')


def badge_risco(nivel: str) -> None:
    nivel = normalizar_nivel(nivel)
    st.badge(NOMES_RISCO[nivel], color=_BADGE_RISCO[nivel])


def normalizar_nivel(valor: object) -> str:
    texto = str(valor).strip().upper()
    if texto in {"MEDIUM", "MÉDIO", "MEDIO"}:
        return "MEDIO"
    if texto in {"HIGH", "ALTO", "CRITICO", "CRÍTICO"}:
        return "ALTO"
    return "BAIXO"


def estado_vazio(icone: str, titulo: str, texto: str, comando: str | None = None) -> None:
    """
    Tela sem dados: explica o motivo e o próximo passo, em vez de empilhar
    alertas. `icone` é um nome do Material Symbols (ex.: "agriculture").
    """
    st.html(
        f"""
        <div class="ar-vazio">
          <span class="ar-vazio-icone">
            <span style="font-family:'Material Symbols Rounded';font-size:32px;color:{VERDE}">{html.escape(icone)}</span>
          </span>
          <h2>{html.escape(titulo)}</h2>
          <p>{texto}</p>
        </div>
        """
    )
    if comando:
        _, meio, _ = st.columns([1, 2, 1])
        meio.code(comando, language="bash")


def bloco_usuario(nome: str, papeis: Iterable[str]) -> None:
    """Avatar com iniciais, nome e papel, para o rodapé do menu."""
    partes = [p for p in str(nome or "").split() if p]
    iniciais = "".join(p[0] for p in partes[:2]).upper() or "?"
    papel = ", ".join(NOMES_PAPEL.get(str(p).lower(), str(p)) for p in papeis) or "Sem perfil"
    st.html(
        f"""
        <div class="ar-usuario">
          <span class="ar-avatar">{html.escape(iniciais)}</span>
          <div>
            <div class="ar-usuario-nome">{html.escape(str(nome or ""))}</div>
            <div class="ar-usuario-papel">{html.escape(papel)}</div>
          </div>
        </div>
        """
    )


def usuario_atual() -> dict:
    """Usuário autenticado, guardado pelo roteador em `app.py`."""
    return st.session_state.get("usuario") or {"username": None, "nome": None, "papeis": []}


# ─── Gráficos ──────────────────────────────────────────────────────────────────

def configurar_matplotlib() -> None:
    """Estilo claro dos gráficos matplotlib, alinhado ao tema."""
    import matplotlib
    from matplotlib import font_manager

    # Só fontes instaladas: uma ausente gera um aviso "findfont" a cada gráfico.
    instaladas = {f.name for f in font_manager.fontManager.ttflist}
    fontes = [f for f in ("Inter", "Segoe UI", "DejaVu Sans") if f in instaladas] or ["sans-serif"]

    matplotlib.rcParams.update({
        "figure.facecolor": "#FFFFFF",
        "axes.facecolor": "#FFFFFF",
        "axes.edgecolor": BORDA,
        "axes.labelcolor": TEXTO_APOIO,
        "axes.titlecolor": TEXTO,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": "#EEF2EC",
        "xtick.color": TEXTO_APOIO,
        "ytick.color": TEXTO_APOIO,
        "text.color": TEXTO,
        "legend.frameon": False,
        "font.family": fontes,
        "font.size": 10,
    })


def estilizar_plotly(fig):
    """Layout claro dos gráficos Plotly, alinhado ao tema."""
    fig.update_layout(
        template="plotly_white",
        font=dict(family="Inter, Segoe UI, sans-serif", color=TEXTO, size=13),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        margin=dict(l=8, r=8, t=24, b=8),
        legend_title_text="",
    )
    fig.update_xaxes(gridcolor="#EEF2EC", linecolor=BORDA)
    fig.update_yaxes(gridcolor="#EEF2EC", linecolor=BORDA)
    return fig
