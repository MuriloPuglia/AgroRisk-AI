# -*- coding: utf-8 -*-
"""
dashboard/pages/historico.py
-----------------------------
Página de histórico detalhado de operações e alertas preditivos do AgroRisk AI.
"""

import os
import sys
import streamlit as st
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_PATH = os.path.join(ROOT, "data", "dataset_agrorisk.csv")

st.set_page_config(
    page_title="AgroRisk AI - Histórico de Operações",
    page_icon="📜",
    layout="wide"
)

st.title("📜 Histórico de Operações e Alertas")
st.markdown("Consulte, filtre e audite todas as operações agrícolas e scores preditivos registrados no sistema.")
st.divider()

@st.cache_data
def carregar_dados():
    if os.path.exists(DATA_PATH):
        df = pd.read_csv(DATA_PATH)
    else:
        # Fallback sintético estruturado
        df = pd.DataFrame({
            "equipamento": ["Trator", "Colheitadeira", "Pulverizador"] * 30,
            "tipo_solo": ["argiloso", "franco", "arenoso"] * 30,
            "chuva_72h": [85, 30, 15] * 30,
            "umidade_solo": [80, 50, 25] * 30,
            "distancia_agua": [80, 300, 600] * 30,
            "declividade": [12, 6, 2] * 30,
            "nivel_risco": ["ALTO", "MEDIO", "BAIXO"] * 30,
            "peso_equipamento": [12000, 15000, 8000] * 30
        })
    return df

df = carregar_dados()

# ─── Filtros Superiores ──────────────────────────────────────────────────

with st.expander("🔍 Filtros de Busca Avançada", expanded=True):
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        filtro_equipamento = st.multiselect(
            "Equipamento",
            df["equipamento"].unique().tolist(),
            default=df["equipamento"].unique().tolist()
        )
    with col2:
        filtro_risco = st.multiselect(
            "Nível de Risco",
            ["ALTO", "MEDIO", "BAIXO"],
            default=["ALTO", "MEDIO", "BAIXO"]
        )
    with col3:
        filtro_solo = st.multiselect(
            "Tipo de Solo",
            df["tipo_solo"].unique().tolist(),
            default=df["tipo_solo"].unique().tolist()
        )
    with col4:
        filtro_umidade = st.slider("Umidade Mínima do Solo (%)", 0, 100, 0)

# Aplicar filtros
df_filtrado = df[
    (df["equipamento"].isin(filtro_equipamento)) &
    (df["nivel_risco"].isin(filtro_risco)) &
    (df["tipo_solo"].isin(filtro_solo)) &
    (df["umidade_solo"] >= filtro_umidade)
]

# ─── Métricas Resumidas ──────────────────────────────────────────────────

k1, k2, k3, k4 = st.columns(4)
k1.metric("Registros Filtrados", len(df_filtrado))
qtd_alto = len(df_filtrado[df_filtrado["nivel_risco"] == "ALTO"])
perc_alto = (qtd_alto / len(df_filtrado) * 100) if len(df_filtrado) > 0 else 0
k2.metric("Alertas Críticos (ALTO)", qtd_alto, f"{perc_alto:.1f}% do total")
k3.metric("Média de Chuva (72h)", f"{df_filtrado['chuva_72h'].mean():.1f} mm" if len(df_filtrado) > 0 else "0 mm")
k4.metric("Média de Umidade", f"{df_filtrado['umidade_solo'].mean():.1f}%" if len(df_filtrado) > 0 else "0%")

st.divider()

# ─── Tabela de Dados e Exportação ────────────────────────────────────────

st.markdown("### 📋 Registros Detalhados")

cores_dict = {"ALTO": "#e74c3c", "MEDIO": "#f39c12", "BAIXO": "#27ae60"}

st.dataframe(
    df_filtrado.style.apply(
        lambda row: [f"background-color:{cores_dict.get(row.get('nivel_risco'), '')}33"] * len(row),
        axis=1
    ),
    use_container_width=True,
    height=400
)

csv_data = df_filtrado.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 Baixar Dados Filtrados em CSV",
    data=csv_data,
    file_name="historico_agrorisk_filtrado.csv",
    mime="text/csv",
    type="primary"
)
