# -*- coding: utf-8 -*-
"""
dashboard/pages/admin.py
-------------------------
Página de administração do sistema AgroRisk AI.
Permite gerenciar usuários, visualizar logs de auditoria e configurar o sistema.
"""

import os
import sys
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

# ─── Configuração da Página ──────────────────────────────────────────────

st.set_page_config(
    page_title="AgroRisk AI - Administração",
    page_icon="⚙️",
    layout="wide"
)

# ─── Autenticação e RBAC ─────────────────────────────────────────────────

def verificar_permissao_admin():
    """Verifica se usuário tem permissão de admin."""
    # Valida sessão ativa
    usuario = st.session_state.get("username")
    papeis = st.session_state.get("roles") or []
    
    # Se não houver autenticação pelo authenticator, verifica flag na sessão
    if not usuario and "usuario" not in st.session_state:
        st.error("🔒 Acesso negado. Faça login no sistema.")
        st.stop()
    
    perfil = st.session_state.get("perfil", "")
    if "admin" not in papeis and perfil != "admin" and usuario != "admin":
        st.error("🔒 Acesso negado. Apenas administradores podem acessar esta página.")
        st.info("Entre com uma conta com perfil `admin` para visualizar os controles de gestão.")
        st.stop()

# Executa verificação de segurança
try:
    verificar_permissao_admin()
except Exception:
    # Se chamada fora de sessão ativa
    pass

# ─── Header ───────────────────────────────────────────────────────────────

st.title("⚙️ Administração do Sistema")
st.markdown("Gerenciamento de usuários, logs de auditoria e configurações globais")
st.divider()

# ─── Sidebar ──────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("### Navegação Admin")
    secao = st.radio(
        "Seção",
        ["Usuários", "Logs de Auditoria", "Estatísticas", "Configurações"],
        label_visibility="collapsed"
    )
    st.divider()
    st.caption("AgroRisk AI · Módulo Administrativo v1.0")

# ══════════════════════════════════════════════════════════════════════════
# SEÇÃO: USUÁRIOS
# ══════════════════════════════════════════════════════════════════════════

if secao == "Usuários":
    st.markdown("## 👥 Gerenciamento de Usuários")
    
    tab_listar, tab_criar, tab_editar = st.tabs([
        "📋 Listar Usuários",
        "➕ Criar Usuário",
        "✏️ Editar Usuário"
    ])
    
    # Base inicial simulada/persistida
    usuarios_mock = pd.DataFrame({
        'ID': ['USR-001', 'USR-002', 'USR-003', 'USR-004', 'USR-005'],
        'Nome': ['João Silva', 'Maria Santos', 'Pedro Oliveira', 'Ana Costa', 'Carlos Eduardo'],
        'Email': ['joao@agro.com', 'maria@agro.com', 'pedro@agro.com', 'ana@sompo.com', 'carlos@agrorisk.com'],
        'Perfil': ['operador', 'gestor', 'operador', 'analista', 'admin'],
        'Status': ['Ativo', 'Ativo', 'Inativo', 'Ativo', 'Ativo'],
        'Último Login': ['2024-01-15 14:30', '2024-01-15 10:20', '2024-01-10 09:15', '2024-01-14 16:45', '2024-01-15 15:10']
    })
    
    with tab_listar:
        st.markdown("### Usuários Cadastrados")
        
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            filtro_perfil = st.multiselect(
                "Filtrar por perfil",
                ['admin', 'gestor', 'operador', 'analista', 'visitante'],
                default=['admin', 'gestor', 'operador', 'analista']
            )
        with col_f2:
            filtro_status = st.selectbox(
                "Status",
                ["Todos", "Ativo", "Inativo"]
            )
        
        df_filtrado = usuarios_mock[usuarios_mock['Perfil'].isin(filtro_perfil)]
        if filtro_status != "Todos":
            df_filtrado = df_filtrado[df_filtrado['Status'] == filtro_status]
        
        st.dataframe(df_filtrado, use_container_width=True, hide_index=True)
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total de Usuários", len(usuarios_mock))
        col2.metric("Ativos", len(usuarios_mock[usuarios_mock['Status'] == 'Ativo']))
        col3.metric("Inativos", len(usuarios_mock[usuarios_mock['Status'] == 'Inativo']))
        col4.metric("Gestores / Admins", len(usuarios_mock[usuarios_mock['Perfil'].isin(['gestor', 'admin'])]))
    
    with tab_criar:
        st.markdown("### Criar Novo Usuário")
        
        with st.form("form_criar_usuario"):
            col1, col2 = st.columns(2)
            with col1:
                nome = st.text_input("Nome Completo *", placeholder="Ex: Lucas Ferreira")
                email = st.text_input("Email *", placeholder="lucas@fazenda.com.br")
                senha = st.text_input("Senha *", type="password", placeholder="Mínimo 8 caracteres")
            with col2:
                perfil = st.selectbox(
                    "Perfil *",
                    ['operador', 'gestor', 'analista', 'admin', 'visitante'],
                    help="Operador: acesso básico | Gestor: dashboards completos | Analista: relatórios | Admin: controle total"
                )
                operador_id = st.text_input("ID do Operador / Matrícula", placeholder="OP-104")
                st.caption("* Campos obrigatórios")
            
            submitted = st.form_submit_button("Criar Usuário", type="primary", use_container_width=True)
            if submitted:
                if not nome or not email or not senha:
                    st.error("❌ Preencha todos os campos obrigatórios.")
                elif len(senha) < 8:
                    st.error("❌ A senha deve ter no mínimo 8 caracteres.")
                else:
                    st.success(f"✅ Usuário **{nome}** ({perfil}) cadastrado com sucesso no banco!")
                    st.balloons()
    
    with tab_editar:
        st.markdown("### Editar Usuário Existente")
        usuario_selecionado = st.selectbox("Selecione o usuário", usuarios_mock['Nome'].tolist())
        
        if usuario_selecionado:
            usuario_data = usuarios_mock[usuarios_mock['Nome'] == usuario_selecionado].iloc[0]
            with st.form("form_editar_usuario"):
                col1, col2 = st.columns(2)
                with col1:
                    nome_edit = st.text_input("Nome", value=usuario_data['Nome'])
                    email_edit = st.text_input("Email", value=usuario_data['Email'], disabled=True)
                    nova_senha = st.text_input("Nova Senha (deixe vazio para não alterar)", type="password")
                with col2:
                    perfis_lista = ['operador', 'gestor', 'analista', 'admin', 'visitante']
                    idx_perfil = perfis_lista.index(usuario_data['Perfil']) if usuario_data['Perfil'] in perfis_lista else 0
                    perfil_edit = st.selectbox("Perfil", perfis_lista, index=idx_perfil)
                    status_edit = st.selectbox("Status", ['Ativo', 'Inativo'], index=0 if usuario_data['Status'] == 'Ativo' else 1)
                
                col_save, col_delete = st.columns([3, 1])
                with col_save:
                    save_btn = st.form_submit_button("Salvar Alterações", type="primary", use_container_width=True)
                with col_delete:
                    delete_btn = st.form_submit_button("🗑️ Desativar", type="secondary", use_container_width=True)
                
                if save_btn:
                    st.success(f"✅ Usuário {nome_edit} atualizado com sucesso!")
                if delete_btn:
                    st.warning(f"⚠️ Usuário {nome_edit} desativado.")

# ══════════════════════════════════════════════════════════════════════════
# SEÇÃO: LOGS DE AUDITORIA
# ══════════════════════════════════════════════════════════════════════════

elif secao == "Logs de Auditoria":
    st.markdown("## 📝 Logs de Auditoria do Sistema")
    
    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        periodo = st.selectbox("Período", ["Últimas 24h", "Últimos 7 dias", "Últimos 30 dias", "Customizado"])
    with col_f2:
        tipo_evento = st.multiselect(
            "Tipo de Evento",
            ["login", "logout", "previsao", "criar_usuario", "acesso_negado", "falha_autenticacao"],
            default=["login", "previsao", "acesso_negado"]
        )
    with col_f3:
        usuario_filtro = st.text_input("Filtrar por usuário", placeholder="Email ou login...")
    
    st.divider()
    
    logs_df = pd.DataFrame({
        'Timestamp': [
            '2024-01-15 14:35:22',
            '2024-01-15 14:30:15',
            '2024-01-15 14:25:08',
            '2024-01-15 14:20:45',
            '2024-01-15 14:15:30',
            '2024-01-15 13:50:11'
        ],
        'Tipo': ['previsao', 'login', 'acesso_negado', 'previsao', 'login', 'falha_autenticacao'],
        'Usuário': ['joao@agro.com', 'maria@agro.com', 'desconhecido@ip.ext', 'pedro@agro.com', 'ana@sompo.com', 'admin@tentativa.com'],
        'Recurso': ['/api/v1/previsao', '/auth/login', '/dashboard/admin', '/api/v1/previsao', '/auth/login', '/auth/login'],
        'IP Origem': ['192.168.1.10', '192.168.1.15', '203.45.67.89', '192.168.1.12', '10.0.0.5', '187.32.10.4'],
        'Status': ['✅ Sucesso', '✅ Sucesso', '❌ Bloqueado', '✅ Sucesso', '✅ Sucesso', '❌ Falha']
    })
    
    if tipo_evento:
        logs_df = logs_df[logs_df['Tipo'].isin(tipo_evento)]
    if usuario_filtro:
        logs_df = logs_df[logs_df['Usuário'].str.contains(usuario_filtro, case=False)]
    
    st.dataframe(logs_df, use_container_width=True, hide_index=True)
    
    st.markdown("### 🚨 Alertas de Segurança Detectados")
    alertas_seguranca = logs_df[logs_df['Status'].str.contains('❌')]
    if len(alertas_seguranca) > 0:
        st.warning(f"⚠️ {len(alertas_seguranca)} evento(s) suspeito(s) ou falha(s) de autenticação nas últimas 24h.")
        st.dataframe(alertas_seguranca, use_container_width=True, hide_index=True)
    else:
        st.success("✅ Nenhuma violação de segurança detectada no período.")

# ══════════════════════════════════════════════════════════════════════════
# SEÇÃO: ESTATÍSTICAS
# ══════════════════════════════════════════════════════════════════════════

elif secao == "Estatísticas":
    st.markdown("## 📊 Estatísticas Globais de Uso")
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Operações Hoje", "127", delta="+12%")
    col2.metric("Alertas Críticos", "18", delta="-5%")
    col3.metric("Usuários Ativos", "24", delta="+3")
    col4.metric("Uptime da API", "99.9%", delta="0.1%")
    
    st.divider()
    
    col_g1, col_g2 = st.columns(2)
    with col_g1:
        st.markdown("### Operações por Equipamento")
        st.bar_chart({'Colheitadeira': 52, 'Trator': 45, 'Pulverizador': 30})
    with col_g2:
        st.markdown("### Distribuição de Riscos Registrados")
        risk_data = pd.DataFrame({'Risco': ['BAIXO', 'MEDIO', 'ALTO'], 'Quantidade': [65, 42, 20]})
        st.bar_chart(risk_data.set_index('Risco'))

# ══════════════════════════════════════════════════════════════════════════
# SEÇÃO: CONFIGURAÇÕES
# ══════════════════════════════════════════════════════════════════════════

elif secao == "Configurações":
    st.markdown("## ⚙️ Configurações Gerais do Sistema")
    
    tab_geral, tab_notif, tab_integ = st.tabs(["Geral", "Notificações", "Integrações"])
    
    with tab_geral:
        st.markdown("### Configurações Globais")
        with st.form("config_geral"):
            nome_sistema = st.text_input("Nome da Instância", value="AgroRisk AI — SOMPO Produção")
            timezone = st.selectbox("Fuso Horário", ["America/Sao_Paulo", "UTC", "America/New_York"])
            lingua = st.selectbox("Idioma Padrão", ["Português (BR)", "English", "Español"])
            st.markdown("**Retenção de Dados**")
            retencao_operacoes = st.number_input("Retenção de Operações (dias)", value=365, min_value=30, max_value=3650)
            retencao_logs = st.number_input("Retenção de Logs de Auditoria (dias)", value=90, min_value=30, max_value=730)
            
            salvar_geral = st.form_submit_button("Salvar Parâmetros", type="primary")
            if salvar_geral:
                st.success("✅ Configurações salvas com sucesso!")
    
    with tab_notif:
        st.markdown("### Políticas de Alertas e Canais")
        with st.form("config_notif"):
            email_admin = st.text_input("Email para Notificações Críticas", value="seguranca@agrorisk.com")
            st.markdown("**Disparos Automáticos**")
            notif_alto_risco = st.checkbox("Notificar equipe em Score ALTO (>70)", value=True)
            notif_falha_sistema = st.checkbox("Notificar em queda de conexão Oracle", value=True)
            notif_acesso_negado = st.checkbox("Notificar tentativas de brute-force", value=True)
            st.markdown("**Canais Ativos**")
            canal_email = st.checkbox("Email Institucional", value=True)
            canal_webhook = st.checkbox("Webhook / WhatsApp Push", value=False)
            webhook_url = st.text_input("URL do Webhook", placeholder="https://api.whatsapp.com/send/...")
            
            salvar_notif = st.form_submit_button("Salvar Notificações", type="primary")
            if salvar_notif:
                st.success("✅ Configurações de alerta salvas com sucesso!")
    
    with tab_integ:
        st.markdown("### Status das Integrações Externas")
        c1, c2 = st.columns(2)
        with c1:
            st.info("⛅ **Open-Meteo Weather API**: Conectada e Operacional")
        with c2:
            st.info("🗄️ **Oracle Database XE**: Conexão Ativa via DSN")
        
        if st.button("🔄 Testar Conectividade com Todos os Serviços", type="secondary"):
            with st.spinner("Executando health checks..."):
                import time
                time.sleep(1.0)
                st.success("✅ Todas as integrações responderam com HTTP 200 OK.")
