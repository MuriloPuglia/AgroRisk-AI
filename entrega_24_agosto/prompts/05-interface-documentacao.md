# Prompt para Pessoa 5: Interface & Documentação

## Contexto do Projeto

Você está trabalhando no **AgroRisk AI**, um sistema de previsão de risco de atolamento de máquinas agrícolas. O projeto está na Sprint 3, com:
- Backend API funcional (FastAPI)
- Banco de dados Oracle integrado
- Modelo ML treinado e operacional
- Sistema de segurança implementado
- Dashboard Streamlit existente (precisa evolução)

## Sua Responsabilidade: Interface & Documentação Completa

Você é responsável por **evoluir a interface do usuário** (dashboard) e **criar toda a documentação técnica e de usuário** do projeto, além de coordenar a gravação do vídeo de apresentação.

---

## Objetivos da Sprint 3

1. **Evoluir o dashboard Streamlit** com novas funcionalidades
2. **Criar interface de administração** para gestão de usuários
3. **Desenvolver diagramas da arquitetura** (fluxo completo)
4. **Documentar toda a solução** (README, manuais, API docs)
5. **Preparar apresentação e vídeo** (até 5 minutos)
6. **Criar guia de instalação e deploy**
7. **Documentar casos de uso** com screenshots

---

## Estrutura de Diretórios a Criar

```
AgroRisk-AI/
├── dashboard/                        # (já existe, você vai evoluir)
│   ├── app.py                       # Dashboard principal (evoluir)
│   ├── pages/                       # CRIAR: Páginas adicionais
│   │   ├── admin.py                # Administração de usuários
│   │   ├── historico.py            # Histórico detalhado
│   │   └── configuracoes.py        # Configurações do sistema
│   └── components/                  # CRIAR: Componentes reutilizáveis
│       ├── charts.py               # Gráficos customizados
│       ├── filters.py              # Filtros e controles
│       └── alerts.py               # Componentes de alerta
│
├── docs/                            # VOCÊ CRIARÁ ESTA PASTA COMPLETA
│   ├── README.md                   # README principal (melhorar o existente)
│   ├── arquitetura/                # Diagramas e documentação técnica
│   │   ├── arquitetura_geral.md   # Visão geral da solução
│   │   ├── fluxo_dados.md         # Fluxo de dados detalhado
│   │   ├── diagrama_componentes.png
│   │   ├── diagrama_fluxo.png
│   │   └── modelo_dados.png
│   ├── manuais/                     # Manuais do usuário
│   │   ├── manual_operador.md     # Para operadores
│   │   ├── manual_gestor.md       # Para gestores
│   │   ├── manual_admin.md        # Para administradores
│   │   └── guia_rapido.md         # Quick start
│   ├── api/                         # Documentação da API
│   │   ├── endpoints.md           # Documentação dos endpoints
│   │   ├── exemplos_uso.md        # Exemplos práticos
│   │   └── postman_collection.json # Coleção Postman
│   ├── instalacao/                  # Guias de instalação
│   │   ├── requisitos.md          # Requisitos do sistema
│   │   ├── instalacao_local.md    # Instalação local
│   │   ├── instalacao_producao.md # Deploy em produção
│   │   └── troubleshooting.md     # Resolução de problemas
│   ├── casos_uso/                   # Casos de uso documentados
│   │   ├── caso_uso_01.md         # Operador consulta risco
│   │   ├── caso_uso_02.md         # Gestor visualiza dashboard
│   │   └── caso_uso_03.md         # Admin gerencia usuários
│   └── apresentacao/                # Materiais de apresentação
│       ├── video_script.md        # Roteiro do vídeo
│       ├── slides.pdf             # Slides da apresentação
│       └── demonstracao.md        # Roteiro de demonstração
│
└── prints/                          # (já existe, você vai expandir)
    ├── dashboard_*.png             # Screenshots do dashboard
    ├── api_*.png                   # Screenshots da API (Swagger)
    └── fluxo_*.png                 # Capturas do fluxo completo
```

---

## Tarefas Detalhadas

### 1. Evolução do Dashboard Streamlit

**Arquivo: `dashboard/pages/admin.py`**

```python
"""
Página de administração do sistema.
Permite gerenciar usuários, visualizar logs e configurar o sistema.
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import requests

# ─── Configuração da Página ──────────────────────────────────────────────

st.set_page_config(
    page_title="AgroRisk AI - Administração",
    page_icon="⚙️",
    layout="wide"
)

# ─── Autenticação (simulada) ─────────────────────────────────────────────

def verificar_permissao_admin():
    """Verifica se usuário tem permissão de admin."""
    # Em produção, verificar token JWT real
    if 'usuario' not in st.session_state:
        st.error("🔒 Acesso negado. Faça login como administrador.")
        st.stop()
    
    if st.session_state.get('perfil') != 'admin':
        st.error("🔒 Acesso negado. Apenas administradores podem acessar esta página.")
        st.stop()

verificar_permissao_admin()

# ─── Header ───────────────────────────────────────────────────────────────

st.title("⚙️ Administração do Sistema")
st.markdown("Gerenciamento de usuários, logs e configurações globais")
st.divider()

# ─── Sidebar ──────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("### Navegação Admin")
    secao = st.radio(
        "Seção",
        ["Usuários", "Logs de Auditoria", "Estatísticas", "Configurações"],
        label_visibility="collapsed"
    )

# ══════════════════════════════════════════════════════════════════════════
# SEÇÃO: USUÁRIOS
# ══════════════════════════════════════════════════════════════════════════

if secao == "Usuários":
    
    st.markdown("## 👥 Gerenciamento de Usuários")
    
    # ── Tabs ──────────────────────────────────────────────────────────────
    
    tab_listar, tab_criar, tab_editar = st.tabs([
        "📋 Listar Usuários",
        "➕ Criar Usuário",
        "✏️ Editar Usuário"
    ])
    
    # ── Tab: Listar ───────────────────────────────────────────────────────
    
    with tab_listar:
        st.markdown("### Usuários Cadastrados")
        
        # Simulação de dados (em produção, buscar da API)
        usuarios_df = pd.DataFrame({
            'ID': ['USR-001', 'USR-002', 'USR-003', 'USR-004'],
            'Nome': ['João Silva', 'Maria Santos', 'Pedro Oliveira', 'Ana Costa'],
            'Email': ['joao@agro.com', 'maria@agro.com', 'pedro@agro.com', 'ana@sompo.com'],
            'Perfil': ['operador', 'gestor', 'operador', 'analista'],
            'Status': ['Ativo', 'Ativo', 'Inativo', 'Ativo'],
            'Último Login': ['2024-01-15 14:30', '2024-01-15 10:20', '2024-01-10 09:15', '2024-01-14 16:45']
        })
        
        # Filtros
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            filtro_perfil = st.multiselect(
                "Filtrar por perfil",
                ['admin', 'gestor', 'operador', 'analista', 'visitante'],
                default=['gestor', 'operador', 'analista']
            )
        with col_f2:
            filtro_status = st.selectbox(
                "Status",
                ["Todos", "Ativo", "Inativo"]
            )
        
        # Aplicar filtros
        df_filtrado = usuarios_df[usuarios_df['Perfil'].isin(filtro_perfil)]
        if filtro_status != "Todos":
            df_filtrado = df_filtrado[df_filtrado['Status'] == filtro_status]
        
        # Exibir tabela
        st.dataframe(
            df_filtrado,
            use_container_width=True,
            hide_index=True
        )
        
        # Estatísticas rápidas
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total de Usuários", len(usuarios_df))
        col2.metric("Ativos", len(usuarios_df[usuarios_df['Status'] == 'Ativo']))
        col3.metric("Inativos", len(usuarios_df[usuarios_df['Status'] == 'Inativo']))
        col4.metric("Gestores", len(usuarios_df[usuarios_df['Perfil'] == 'gestor']))
    
    # ── Tab: Criar ────────────────────────────────────────────────────────
    
    with tab_criar:
        st.markdown("### Criar Novo Usuário")
        
        with st.form("form_criar_usuario"):
            col1, col2 = st.columns(2)
            
            with col1:
                nome = st.text_input("Nome Completo *", placeholder="João da Silva")
                email = st.text_input("Email *", placeholder="joao.silva@empresa.com")
                senha = st.text_input("Senha *", type="password", placeholder="Mínimo 8 caracteres")
            
            with col2:
                perfil = st.selectbox(
                    "Perfil *",
                    ['operador', 'gestor', 'analista', 'admin', 'visitante'],
                    help="Operador: acesso básico | Gestor: dashboards completos | Analista: relatórios | Admin: tudo"
                )
                operador_id = st.text_input("ID do Operador (opcional)", placeholder="OP-001")
                st.markdown("*Campos obrigatórios")
            
            submitted = st.form_submit_button("Criar Usuário", type="primary", use_container_width=True)
            
            if submitted:
                if not nome or not email or not senha:
                    st.error("❌ Preencha todos os campos obrigatórios")
                elif len(senha) < 8:
                    st.error("❌ A senha deve ter no mínimo 8 caracteres")
                else:
                    # Em produção: fazer POST para /api/v1/usuarios
                    st.success(f"✅ Usuário {nome} criado com sucesso!")
                    st.balloons()
    
    # ── Tab: Editar ───────────────────────────────────────────────────────
    
    with tab_editar:
        st.markdown("### Editar Usuário Existente")
        
        usuario_selecionado = st.selectbox(
            "Selecione o usuário",
            usuarios_df['Nome'].tolist()
        )
        
        if usuario_selecionado:
            # Buscar dados do usuário
            usuario_data = usuarios_df[usuarios_df['Nome'] == usuario_selecionado].iloc[0]
            
            with st.form("form_editar_usuario"):
                col1, col2 = st.columns(2)
                
                with col1:
                    nome_edit = st.text_input("Nome", value=usuario_data['Nome'])
                    email_edit = st.text_input("Email", value=usuario_data['Email'], disabled=True)
                    nova_senha = st.text_input("Nova Senha (deixe vazio para não alterar)", type="password")
                
                with col2:
                    perfil_edit = st.selectbox(
                        "Perfil",
                        ['operador', 'gestor', 'analista', 'admin', 'visitante'],
                        index=['operador', 'gestor', 'analista', 'admin', 'visitante'].index(usuario_data['Perfil'])
                    )
                    status_edit = st.selectbox(
                        "Status",
                        ['Ativo', 'Inativo'],
                        index=0 if usuario_data['Status'] == 'Ativo' else 1
                    )
                
                col_save, col_delete = st.columns([3, 1])
                
                with col_save:
                    save_btn = st.form_submit_button("Salvar Alterações", type="primary", use_container_width=True)
                
                with col_delete:
                    delete_btn = st.form_submit_button("🗑️ Excluir", type="secondary", use_container_width=True)
                
                if save_btn:
                    st.success(f"✅ Usuário {nome_edit} atualizado com sucesso!")
                
                if delete_btn:
                    st.error(f"⚠️ Usuário {nome_edit} foi excluído")

# ══════════════════════════════════════════════════════════════════════════
# SEÇÃO: LOGS DE AUDITORIA
# ══════════════════════════════════════════════════════════════════════════

elif secao == "Logs de Auditoria":
    
    st.markdown("## 📝 Logs de Auditoria")
    
    # Filtros
    col_f1, col_f2, col_f3 = st.columns(3)
    
    with col_f1:
        periodo = st.selectbox(
            "Período",
            ["Últimas 24h", "Últimos 7 dias", "Últimos 30 dias", "Customizado"]
        )
    
    with col_f2:
        tipo_evento = st.multiselect(
            "Tipo de Evento",
            ["login", "logout", "criar", "atualizar", "deletar", "acesso_negado"],
            default=["login", "acesso_negado"]
        )
    
    with col_f3:
        usuario_filtro = st.text_input("Filtrar por usuário", placeholder="ID ou nome")
    
    st.divider()
    
    # Simulação de logs
    logs_df = pd.DataFrame({
        'Timestamp': [
            '2024-01-15 14:35:22',
            '2024-01-15 14:30:15',
            '2024-01-15 14:25:08',
            '2024-01-15 14:20:45',
            '2024-01-15 14:15:30'
        ],
        'Tipo': ['criar', 'login', 'acesso_negado', 'atualizar', 'login'],
        'Usuário': ['joao@agro.com', 'maria@agro.com', 'visitante@test.com', 'pedro@agro.com', 'ana@sompo.com'],
        'Recurso': ['operacao', 'autenticacao', 'usuarios', 'alerta', 'autenticacao'],
        'IP Origem': ['192.168.1.10', '192.168.1.15', '203.45.67.89', '192.168.1.12', '10.0.0.5'],
        'Status': ['✅ Sucesso', '✅ Sucesso', '❌ Falha', '✅ Sucesso', '✅ Sucesso']
    })
    
    # Filtrar logs
    if tipo_evento:
        logs_df = logs_df[logs_df['Tipo'].isin(tipo_evento)]
    
    if usuario_filtro:
        logs_df = logs_df[logs_df['Usuário'].str.contains(usuario_filtro, case=False)]
    
    # Exibir logs
    st.dataframe(
        logs_df,
        use_container_width=True,
        hide_index=True
    )
    
    # Alertas de segurança
    st.markdown("### 🚨 Alertas de Segurança")
    
    alertas_seguranca = logs_df[logs_df['Tipo'] == 'acesso_negado']
    
    if len(alertas_seguranca) > 0:
        st.warning(f"⚠️ {len(alertas_seguranca)} tentativa(s) de acesso negado nas últimas 24h")
        st.dataframe(alertas_seguranca, use_container_width=True, hide_index=True)
    else:
        st.success("✅ Nenhuma tentativa de acesso não autorizado detectada")

# ══════════════════════════════════════════════════════════════════════════
# SEÇÃO: ESTATÍSTICAS
# ══════════════════════════════════════════════════════════════════════════

elif secao == "Estatísticas":
    
    st.markdown("## 📊 Estatísticas do Sistema")
    
    # Métricas principais
    col1, col2, col3, col4 = st.columns(4)
    
    col1.metric("Operações Hoje", "127", delta="+12%")
    col2.metric("Alertas Gerados", "45", delta="-5%")
    col3.metric("Usuários Ativos", "24", delta="+3")
    col4.metric("Uptime", "99.8%", delta="0.1%")
    
    st.divider()
    
    # Gráficos
    col_g1, col_g2 = st.columns(2)
    
    with col_g1:
        st.markdown("### Operações por Equipamento")
        # Gráfico de barras (simulado)
        st.bar_chart({
            'Trator': 45,
            'Colheitadeira': 52,
            'Pulverizador': 30
        })
    
    with col_g2:
        st.markdown("### Distribuição de Risco")
        # Gráfico de pizza (simulado)
        risk_data = pd.DataFrame({
            'Risco': ['BAIXO', 'MEDIO', 'ALTO'],
            'Quantidade': [65, 42, 20]
        })
        st.bar_chart(risk_data.set_index('Risco'))

# ══════════════════════════════════════════════════════════════════════════
# SEÇÃO: CONFIGURAÇÕES
# ══════════════════════════════════════════════════════════════════════════

elif secao == "Configurações":
    
    st.markdown("## ⚙️ Configurações do Sistema")
    
    tab_geral, tab_notif, tab_integ = st.tabs([
        "Geral",
        "Notificações",
        "Integrações"
    ])
    
    with tab_geral:
        st.markdown("### Configurações Gerais")
        
        with st.form("config_geral"):
            nome_sistema = st.text_input("Nome do Sistema", value="AgroRisk AI")
            timezone = st.selectbox("Timezone", ["America/Sao_Paulo", "UTC", "America/New_York"])
            lingua = st.selectbox("Idioma Padrão", ["Português (BR)", "English", "Español"])
            
            st.markdown("**Retenção de Dados**")
            retencao_operacoes = st.number_input("Operações (dias)", value=365, min_value=30, max_value=3650)
            retencao_logs = st.number_input("Logs de auditoria (dias)", value=90, min_value=30, max_value=730)
            
            salvar_geral = st.form_submit_button("Salvar Configurações", type="primary")
            
            if salvar_geral:
                st.success("✅ Configurações salvas com sucesso!")
    
    with tab_notif:
        st.markdown("### Configurações de Notificações")
        
        with st.form("config_notif"):
            email_admin = st.text_input("Email do Administrador", value="admin@agrorisk.com")
            
            st.markdown("**Alertas Automáticos**")
            notif_alto_risco = st.checkbox("Notificar em risco ALTO", value=True)
            notif_falha_sistema = st.checkbox("Notificar em falha do sistema", value=True)
            notif_acesso_negado = st.checkbox("Notificar em tentativa de acesso negado", value=True)
            
            st.markdown("**Canais de Notificação**")
            canal_email = st.checkbox("Email", value=True)
            canal_webhook = st.checkbox("Webhook", value=False)
            webhook_url = st.text_input("URL do Webhook", placeholder="https://...")
            
            salvar_notif = st.form_submit_button("Salvar Configurações", type="primary")
            
            if salvar_notif:
                st.success("✅ Configurações de notificações salvas!")
    
    with tab_integ:
        st.markdown("### Integrações Externas")
        
        st.markdown("**APIs Climáticas**")
        status_openmeteo = st.checkbox("Open-Meteo API", value=True, disabled=True)
        st.caption("✅ Conectado")
        
        st.markdown("**Banco de Dados**")
        status_oracle = st.checkbox("Oracle Database", value=True, disabled=True)
        st.caption("✅ Conectado")
        
        if st.button("Testar Conexões", type="secondary"):
            with st.spinner("Testando conexões..."):
                import time
                time.sleep(1.5)
                st.success("✅ Todas as conexões estão funcionando corretamente")
```

---

### 2. Documentação Principal - README

**Arquivo: `docs/README.md`** (atualizar o existente)

```markdown
# AgroRisk AI — Previsão de Risco de Atolamento em Operações Agrícolas

<p align="center">
<img src="../assets/logo-fiap.png" width="300">
</p>

<p align="center">
<strong>Sistema inteligente de previsão de risco para operações agrícolas</strong><br>
Transformando gestão reativa em preventiva através de Machine Learning
</p>

<p align="center">
<img src="https://img.shields.io/badge/Sprint-3-blue" />
<img src="https://img.shields.io/badge/Python-3.9+-green" />
<img src="https://img.shields.io/badge/FastAPI-0.109-teal" />
<img src="https://img.shields.io/badge/Streamlit-1.29-red" />
<img src="https://img.shields.io/badge/Oracle-SQL-orange" />
<img src="https://img.shields.io/badge/ML-RandomForest-purple" />
</p>

---

## 📋 Índice

- [Visão Geral](#-visão-geral)
- [Problema e Solução](#-problema-e-solução)
- [Arquitetura](#-arquitetura)
- [Funcionalidades](#-funcionalidades)
- [Tecnologias](#-tecnologias)
- [Instalação](#-instalação)
- [Uso](#-uso)
- [API](#-api)
- [Segurança](#-segurança)
- [Equipe](#-equipe)
- [Licença](#-licença)

---

## 🎯 Visão Geral

O **AgroRisk AI** é uma solução completa de previsão de risco operacional para o agronegócio, desenvolvida para a **SOMPO Seguros** como parte do **Challenge Sprint 3 da FIAP**. O sistema calcula um **score de risco de 0 a 100** para operações com equipamentos agrícolas pesados, prevenindo atolamentos e acidentes através de análise preditiva.

### 📊 Resultados

- **~95% de acurácia** no conjunto de teste
- **~89.6% em validação cruzada** (5-fold CV)
- **60% da solução funcional** (MVP Sprint 3)
- **300+ operações simuladas** persistidas

### 🎯 Público-Alvo

| Persona | Benefício |
|---------|-----------|
| **Operador** | Alerta antes de iniciar operação em área de risco |
| **Gestor** | Dashboard consolidado de todas as operações |
| **Seguradora** | Dados para refinar cálculo de prêmios e sinistralidade |

---

## 🚜 Problema e Solução

### O Problema

Equipamentos agrícolas pesados (colheitadeiras, tratores, pulverizadores) estão sujeitos a **riscos operacionais graves**:

- **Atolamento** em solo saturado próximo a corpos d'água
- **Custos elevados** com resgate e reparo
- **Perda de janela operacional** (atraso na colheita)
- **Risco de perda total** do equipamento

Atualmente, o operador decide com base em **experiência visual**, o que falha em **casos limítrofes** (solo aparentemente firme mas instável).

### A Solução

O AgroRisk AI calcula um **score de risco preditivo** baseado em:

- 🌧️ Dados climáticos (chuva acumulada, temperatura)
- 🌱 Características do solo (tipo, umidade, declividade)
- 🚜 Perfil do equipamento (peso, tipo de pneu)
- 📍 Localização (proximidade de corpos d'água)
- 📊 Histórico operacional da área

**Saída**:
- Score 0-100
- Classificação: BAIXO / MÉDIO / ALTO
- Recomendação clara: proceder / cautela / adiar

---

## 🏗️ Arquitetura

### Visão Geral

```
┌─────────────────────────────────────────────────────────────────────┐
│                         CAMADA DE APRESENTAÇÃO                       │
│  ┌────────────────┐  ┌────────────────┐  ┌──────────────────────┐ │
│  │   Dashboard    │  │  API Swagger   │  │  Interface Admin     │ │
│  │   Streamlit    │  │  (FastAPI)     │  │  (Gerenciamento)     │ │
│  └────────────────┘  └────────────────┘  └──────────────────────┘ │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
┌────────────────────────────────▼────────────────────────────────────┐
│                          CAMADA DE API                               │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  FastAPI (Backend Python)                                     │  │
│  │  - Autenticação JWT                                           │  │
│  │  - Autorização RBAC                                           │  │
│  │  - Validação de entrada (Pydantic)                            │  │
│  │  - Sistema de auditoria                                       │  │
│  └──────────────────────────────────────────────────────────────┘  │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
┌────────────────────────────────▼────────────────────────────────────┐
│                     CAMADA DE SERVIÇOS                               │
│  ┌────────────────┐  ┌────────────────┐  ┌──────────────────────┐ │
│  │   Serviço de   │  │   Serviço de   │  │    Integração com    │ │
│  │    Previsão    │  │  Persistência  │  │    Fontes Externas   │ │
│  │      (ML)      │  │    (Oracle)    │  │   (Open-Meteo, IoT)  │ │
│  └────────────────┘  └────────────────┘  └──────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
                                 │
┌────────────────────────────────▼────────────────────────────────────┐
│                       CAMADA DE DADOS                                │
│  ┌────────────────┐  ┌────────────────┐  ┌──────────────────────┐ │
│  │  Modelo Random │  │  Banco Oracle  │  │   APIs Climáticas    │ │
│  │     Forest     │  │  (SENSORES_OP, │  │   (Open-Meteo)       │ │
│  │   (.pkl)       │  │   ALERTAS)     │  │                      │ │
│  └────────────────┘  └────────────────┘  └──────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

### Fluxo de Dados

1. **Coleta**: APIs climáticas + Sensores IoT + Cadastro manual
2. **Validação**: Sanitização e validação de consistência física
3. **Processamento**: Encoding, escalonamento, preparação de features
4. **Predição**: Random Forest calcula score e probabilidades
5. **Persistência**: Operação + Alerta gravados no Oracle
6. **Apresentação**: Dashboard exibe score e recomendação

📄 Veja [Arquitetura Detalhada](docs/arquitetura/arquitetura_geral.md)

---

## ✨ Funcionalidades

### Sprint 3 - MVP (60% funcional)

#### 🔹 Backend & API REST

- ✅ API FastAPI com endpoints `/api/v1/previsao` e `/api/v1/estatisticas`
- ✅ Validação automática de entrada com Pydantic
- ✅ Tratamento de exceções robusto
- ✅ Documentação Swagger automática (`/docs`)
- ✅ Health check (`/health`)

#### 🔹 Autenticação & Segurança

- ✅ Sistema JWT (access + refresh tokens)
- ✅ Controle de acesso RBAC (5 perfis)
- ✅ Hashing bcrypt de senhas
- ✅ Logs de auditoria estruturados
- ✅ Rate limiting e sanitização

#### 🔹 Integração de Dados

- ✅ Cliente API Open-Meteo (dados climáticos)
- ✅ Simulador realista de sensores IoT
- ✅ Validadores de consistência física
- ✅ Sistema de cache configurável
- ✅ Pipeline de normalização multi-fonte

#### 🔹 Engenharia de Dados

- ✅ Schema Oracle otimizado (constraints + índices)
- ✅ Procedures e funções armazenadas
- ✅ Views analíticas para dashboards
- ✅ Pipeline de validação de integridade
- ✅ Queries de agregação e relatórios

#### 🔹 Interface & Visualização

- ✅ Dashboard Streamlit multi-página
- ✅ Previsão de risco em tempo real
- ✅ Visão geral com gráficos analíticos
- ✅ Métricas do modelo (matriz de confusão, CV)
- ✅ Painel administrativo (gestão de usuários)

---

## 🛠️ Tecnologias

### Core

| Tecnologia | Versão | Propósito |
|------------|--------|-----------|
| Python | 3.9+ | Linguagem principal |
| FastAPI | 0.109 | API REST |
| Streamlit | 1.29 | Dashboard interativo |
| Oracle DB | 19c+ | Persistência de dados |
| Scikit-learn | 1.3.2 | Machine Learning |

### Bibliotecas Python

```
fastapi==0.109.0
uvicorn[standard]==0.27.0
streamlit==1.29.0
scikit-learn==1.3.2
pandas==2.1.4
numpy==1.26.2
oracledb==1.4.2
pydantic==2.5.0
bcrypt==4.1.2
pyjwt==2.8.0
requests==2.31.0
python-dotenv==1.0.0
```

### Infraestrutura

- **Banco de Dados**: Oracle SQL Developer / SQL*Plus
- **Versionamento**: Git + GitHub
- **Documentação**: Markdown + Mermaid
- **Testes**: Pytest (planejado)

---

## 📦 Instalação

### Pré-requisitos

- Python 3.9 ou superior
- Git
- Acesso ao banco Oracle (credenciais FIAP)
- 2GB RAM mínimo

### Passo a Passo

```bash
# 1. Clonar o repositório
git clone https://github.com/seu-usuario/AgroRisk-AI.git
cd AgroRisk-AI

# 2. Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# 3. Instalar dependências
pip install -r requirements.txt

# 4. Configurar variáveis de ambiente
cp backend/.env.example backend/.env
# Editar backend/.env com suas credenciais Oracle

# 5. Criar tabelas no Oracle
sqlplus usuario/senha@host:porta/servico
@sql/create_tables.sql
@sql/01_otimizacao_schema.sql
@sql/02_procedures.sql
@sql/security/create_users_table.sql
@sql/security/create_audit_log.sql

# 6. Popular dados iniciais (opcional)
python python/gerador_dataset.py  # Gerar dataset
python python/modelo_ml.py         # Treinar modelo
@sql/inserts_dados.sql            # Popular banco (SQL Developer)

# 7. Executar a API
cd backend
uvicorn app:app --reload --host 0.0.0.0 --port 8000

# 8. Executar o Dashboard (em outro terminal)
cd dashboard
streamlit run app.py
```

### Acessos

- **API**: http://localhost:8000
- **Swagger**: http://localhost:8000/docs
- **Dashboard**: http://localhost:8501

📄 Veja [Guia de Instalação Completo](docs/instalacao/instalacao_local.md)

---

## 🚀 Uso

### 1. Via Dashboard (recomendado)

1. Acesse http://localhost:8501
2. Navegue para **"Previsão de Risco"**
3. Preencha os dados da operação (ou simule com sensores IoT)
4. Clique em **"Calcular Risco"**
5. Visualize o score, nível e recomendação

📄 Veja [Manual do Usuário](docs/manuais/manual_operador.md)

### 2. Via API

```bash
curl -X POST "http://localhost:8000/api/v1/previsao" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_TOKEN_JWT" \
  -d '{
    "equipamento": "Colheitadeira",
    "peso_equipamento": 12000,
    "tipo_pneu": "padrao",
    "chuva_72h": 85.5,
    "temperatura": 28.0,
    "tipo_solo": "argiloso",
    "umidade_solo": 78.5,
    "declividade": 8.5,
    "distancia_agua": 150.0,
    "hora_operacao": 14,
    "historico_atolamentos": 3,
    "fonte_dados": "IOT"
  }'
```

**Resposta**:

```json
{
  "success": true,
  "timestamp": "2024-01-15T14:35:22",
  "operacao_id": "20240115143522123456",
  "previsao": {
    "score": 87.3,
    "nivel_risco": "ALTO",
    "probabilidade_baixo": 2.1,
    "probabilidade_medio": 10.6,
    "probabilidade_alto": 87.3,
    "recomendacao": "⛔ OPERAÇÃO NÃO RECOMENDADA...",
    "fatores_principais": [
      "Proximidade de corpos d'água",
      "Umidade do solo",
      "Chuva acumulada (72h)"
    ]
  }
}
```

📄 Veja [Documentação da API](docs/api/endpoints.md)

---

## 🔒 Segurança

### Autenticação

Sistema JWT com access tokens (30min) e refresh tokens (7 dias).

**Login**:

```bash
POST /api/v1/auth/login
{
  "email": "operador@agro.com",
  "senha": "senha_segura"
}
```

### Perfis e Permissões

| Perfil | Permissões |
|--------|------------|
| **Admin** | Acesso total (gerenciar usuários, sistema, logs) |
| **Gestor** | Criar operações, gerar relatórios, gerenciar equipamentos |
| **Operador** | Criar operações, visualizar alertas |
| **Analista** | Visualizar dados, gerar relatórios, logs de auditoria |
| **Visitante** | Somente leitura |

### Proteções Implementadas

- ✅ SQL Injection (queries parametrizadas)
- ✅ XSS (sanitização de inputs)
- ✅ Brute-force (rate limiting)
- ✅ HTTPS (configurável)
- ✅ Auditoria completa (todos os acessos)

📄 Veja [Política de Segurança](docs/politica_seguranca.md)

---

## 👥 Equipe

| Nome | RM | Responsabilidade (Sprint 3) |
|------|----|-----------------------------|
| Danilo Lopes Almeida | RM573041 | Backend & Orquestração |
| Ana Beatriz Grião Mariano | RM570058 | Engenharia de Dados |
| Murilo Puglia Nunes | RM568778 | Integração de Fontes |
| Rodnei Reis | RM57287 | Segurança da Informação |
| Miryam Marcele Defanti Araújo | RM573988 | Interface & Documentação |

**Tutora**: Nicolly de Souza  
**Instituição**: FIAP - Faculdade de Informática e Administração Paulista  
**Challenge**: Sompo Seguros  
**Ano**: 2024

---

## 📹 Vídeo de Apresentação

🎥 **Sprint 3**: https://youtu.be/LINK_DO_VIDEO

Roteiro:
1. Introdução ao problema (30s)
2. Demonstração do fluxo completo (2min)
3. Arquitetura técnica (1min)
4. Diferenciais e próximos passos (1min)

📄 Veja [Roteiro do Vídeo](docs/apresentacao/video_script.md)

---

## 📄 Licença

<img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/cc.svg"><img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/by.svg">

Este projeto está licenciado sob **CC BY 4.0** - veja [LICENSE](LICENSE) para detalhes.

---

## 📚 Documentação Adicional

- [Arquitetura Geral](docs/arquitetura/arquitetura_geral.md)
- [Fluxo de Dados](docs/arquitetura/fluxo_dados.md)
- [Manual do Operador](docs/manuais/manual_operador.md)
- [Manual do Gestor](docs/manuais/manual_gestor.md)
- [Documentação da API](docs/api/endpoints.md)
- [Guia de Instalação](docs/instalacao/instalacao_local.md)
- [Troubleshooting](docs/instalacao/troubleshooting.md)

---

**Desenvolvido com ❤️ pela equipe AgroRisk para o Challenge SOMPO 2024**
```

---

## Checklist de Entregas

- [ ] Dashboard Streamlit evoluído com novas páginas
- [ ] Interface de administração funcional
- [ ] Componentes reutilizáveis (charts, filters, alerts)
- [ ] README principal atualizado e completo
- [ ] Documentação de arquitetura com diagramas
- [ ] Manuais de usuário (operador, gestor, admin)
- [ ] Documentação da API (endpoints, exemplos)
- [ ] Guias de instalação (local e produção)
- [ ] Casos de uso documentados com screenshots
- [ ] Vídeo de apresentação (até 5 minutos)
- [ ] Slides de apresentação
- [ ] Roteiro de demonstração
- [ ] Coleção Postman da API
- [ ] Troubleshooting guide

---

## Critérios de Avaliação

1. **Qualidade da Interface** (25%): Usabilidade, clareza, design
2. **Documentação Técnica** (25%): Arquitetura, diagramas, APIs
3. **Manuais de Usuário** (20%): Clareza, completude, screenshots
4. **Apresentação** (20%): Vídeo, roteiro, demonstração
5. **Instalação e Deploy** (10%): Guias, reprodutibilidade

---

Boa sorte! 📝🎬
