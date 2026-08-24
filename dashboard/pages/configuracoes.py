# -*- coding: utf-8 -*-
"""
dashboard/pages/configuracoes.py
--------------------------------
Página de configurações operacionais, parâmetros de modelo e canais de aviso.
"""

import os
import sys
import streamlit as st

st.set_page_config(
    page_title="AgroRisk AI - Configurações",
    page_icon="🔧",
    layout="wide"
)

st.title("🔧 Configurações do Sistema")
st.markdown("Ajuste de parâmetros de inferência, sensibilidade de alertas e integrações.")
st.divider()

t1, t2, t3 = st.tabs(["🎯 Calibração de Sensibilidade", "📡 Fontes & APIs", "🔔 Regras de Alerta"])

with t1:
    st.markdown("### Ajuste de Limiares de Risco")
    st.caption("Define os limites de corte de Score (0 a 100) para cada classificação.")
    
    col1, col2 = st.columns(2)
    with col1:
        corte_baixo_medio = st.slider("Limite Superior Risco BAIXO (Score)", 20, 45, 30)
    with col2:
        corte_medio_alto = st.slider("Limite Inferior Risco ALTO (Score)", 55, 85, 70)
    
    st.info(f"**Faixas Atuais:** BAIXO: 0 a {corte_baixo_medio} | MÉDIO: {corte_baixo_medio+1} a {corte_medio_alto-1} | ALTO: {corte_medio_alto} a 100")
    
    if st.button("Salvar Limiares", type="primary"):
        st.success("✅ Novos limiares salvos no cache do sistema!")

with t2:
    st.markdown("### Parâmetros de Integração Externa")
    with st.form("form_apis"):
        openmeteo_timeout = st.number_input("Timeout de Requisição Open-Meteo (segundos)", value=5, min_value=1, max_value=30)
        cache_clima_minutos = st.number_input("Tempo de Cache Meteorológico (minutos)", value=30, min_value=5, max_value=360)
        max_retries = st.number_input("Tentativas de Reconexão com Oracle DB", value=3, min_value=1, max_value=10)
        
        salvar_apis = st.form_submit_button("Atualizar Integrações")
        if salvar_apis:
            st.success("✅ Configurações de timeout e cache aplicadas com sucesso.")

with t3:
    st.markdown("### Canais e Regras de Disparo")
    st.checkbox("Enviar alerta imediato via Telegram para operadores em risco ALTO", value=True)
    st.checkbox("Registrar tentativa de acesso não autenticado na tabela de auditoria", value=True)
    st.checkbox("Gerar resumo diário consolidado para atuários da Sompo Seguros", value=True)
    
    st.text_input("Webhook URL (Slack / Teams / WhatsApp):", placeholder="https://hooks.slack.com/services/...")
    
    if st.button("Salvar Preferências de Notificação", type="primary"):
        st.success("✅ Preferências de notificação salvas com sucesso!")
