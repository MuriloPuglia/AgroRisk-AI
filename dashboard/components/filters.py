# -*- coding: utf-8 -*-
"""
dashboard/components/filters.py
--------------------------------
Componentes reutilizáveis de controles, formulários e seletores de filtros.
"""

from typing import Dict, Any, Tuple, Optional
import streamlit as st


def render_iot_controls(cidades_gleba: list) -> Tuple[str, str, bool, bool]:
    """
    Renderiza os seletores de cidade e cenário IoT com botões de disparo.
    Retorna: (gleba_label, cenario_iot, btn_ler_sensores, btn_clima_real)
    """
    c1, c2, c3, c4 = st.columns([2, 1.5, 1.2, 1.2])
    with c1:
        gleba_label = st.selectbox(
            "Cidade da Gleba",
            [item["label"] for item in cidades_gleba],
            help="Selecione a cidade da propriedade agrícola para previsão meteorológica."
        )
    with c2:
        cenario_iot = st.selectbox(
            "Cenário de Teste",
            ["aleatorio", "critico", "moderado", "seguro"],
            format_func=lambda x: {
                "aleatorio": "🎲 Aleatório",
                "critico":   "🔴 Crítico (Alto Risco)",
                "moderado":  "🟡 Moderado",
                "seguro":    "🟢 Seguro (Baixo Risco)",
            }[x],
        )
    with c3:
        st.markdown("<div style='margin-top:28px'></div>", unsafe_allow_html=True)
        btn_sensores = st.button("📡 Sensores", type="secondary", use_container_width=True)
    with c4:
        st.markdown("<div style='margin-top:28px'></div>", unsafe_allow_html=True)
        btn_clima = st.button("⛅ Clima Real", type="primary", use_container_width=True)

    return gleba_label, cenario_iot, btn_sensores, btn_clima


def sanitize_slider_val(val: Any, min_val: int, max_val: int, default_val: int) -> int:
    """Garante que o valor inicial do slider seja um inteiro válido dentro dos limites."""
    try:
        n = int(float(val))
        return max(min_val, min(max_val, n))
    except (TypeError, ValueError):
        return default_val
