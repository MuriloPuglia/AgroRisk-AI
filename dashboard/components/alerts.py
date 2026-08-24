# -*- coding: utf-8 -*-
"""
dashboard/components/alerts.py
-------------------------------
Componentes reutilizáveis de alertas visuais, badges e cartões de score de risco.
"""

from typing import Dict, Optional
import streamlit as st

CORES = {"ALTO": "#e74c3c", "MEDIO": "#f39c12", "BAIXO": "#27ae60"}
ICONES = {"ALTO": "🔴", "MEDIO": "🟡", "BAIXO": "🟢"}

RECOMENDACOES = {
    "ALTO": "**Operação não recomendada.** Solo saturado e/ou proximidade crítica de corpos d'água. Suspenda as atividades até melhora das condições climáticas.",
    "MEDIO": "**Prossiga com cautela.** Monitore a umidade do solo e reduza a velocidade em áreas inclinadas. Prefira pneus de esteira ou alta flutuação.",
    "BAIXO": "**Condições favoráveis para operação.** Mantenha monitoramento padrão e verifique o histórico da área antes de iniciar.",
}


def render_risk_banner(nivel: str, score: float) -> None:
    """Renderiza o banner principal com score e nível de risco."""
    cor = CORES.get(nivel, "#3498db")
    st.markdown(
        f"""
        <div style="background:{cor}22; border:2px solid {cor};
                    border-radius:16px; padding:24px; text-align:center;
                    margin-bottom:20px;">
            <div style="font-size:1.8rem; font-weight:800;
                        color:{cor}; margin:8px 0;">RISCO {nivel}</div>
            <div style="font-size:4rem; font-weight:900;
                        color:{cor}; line-height:1;">{score:.1f}</div>
            <div style="color:#aaa; font-size:0.9rem;">score de risco (0–100)</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_probability_bars(probs: Dict[str, float]) -> None:
    """Renderiza barras de probabilidade por classe de risco."""
    st.markdown("**Probabilidade por classe:**")
    for classe in ["ALTO", "MEDIO", "BAIXO"]:
        p = probs.get(classe, 0.0)
        st.progress(int(p), text=f"{ICONES.get(classe, '⚪')} {classe}: {p:.1f}%")


def render_recommendation_card(nivel: str) -> None:
    """Renderiza o cartão com a recomendação da IA para o operador."""
    bg_rec = {"ALTO": "#e74c3c22", "MEDIO": "#f39c1222", "BAIXO": "#27ae6022"}
    texto = RECOMENDACOES.get(nivel, "Avalie as condições de campo com atenção.")
    st.markdown(
        f"""
        <div style="background:{bg_rec.get(nivel, '#333')}; border-radius:10px;
                    padding:14px 18px; margin-top:10px; border-left: 4px solid {CORES.get(nivel, '#fff')};">
            {texto}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sensor_card(col, label: str, valor: any, unidade: str, fonte: str) -> None:
    """Renderiza um mini card de leitura de sensor IoT/Clima/GPS."""
    cores_fonte = {"IoT": "#3b82f6", "API": "#8b5cf6", "GPS": "#10b981", "Manual": "#6b7280"}
    cor = cores_fonte.get(fonte, "#3b82f6")
    col.markdown(
        f"""
        <div style="border:1px solid {cor}; border-radius:10px;
                    padding:12px 16px; border-bottom:4px solid {cor};
                    display:flex; align-items:center; justify-content:space-between; gap:12px;
                    background: #111827;">
            <div style="flex:1; min-width:0;">
                <span style="display:inline-block; font-size:0.6rem; font-weight:700;
                             text-transform:uppercase; letter-spacing:0.8px;
                             padding:2px 6px; border-radius:4px;
                             background:{cor}22; color:{cor}; margin-bottom:4px;">{fonte}</span>
                <div style="font-size:0.78rem; color:#9ca3af; white-space:nowrap;
                            overflow:hidden; text-overflow:ellipsis;">{label}</div>
            </div>
            <div style="font-size:2rem; font-weight:800; color:#f9fafb;
                        line-height:1; white-space:nowrap;">
                {valor}<span style="font-size:0.9rem; color:#6b7280; font-weight:400;"> {unidade}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
