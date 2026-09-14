# Prompt Sprint 4 — Miryam Marcele Defanti Araújo (RM573988)
## Interface (Dashboard) & Documentação Final | Entrega: 28/09/2026

---

### 🎯 Missão
Transformar o dashboard atual em um painel completo de tendências de risco por equipamento, região e operação, com alertas/recomendações claros. Consolidar **toda a documentação final do repositório** (README, arquitetura, manuais, instruções, link do vídeo) para a entrega ao cliente (Sompo). Preparar o roteiro do vídeo de 5 minutos.

---

### 📋 Tarefas Obrigatórias (conforme requisitos da Sprint 4)

#### 1. Dashboard — Relatórios & Tendências (Requisito: "Relatórios, Alertas e Visualização")
Criar **3 novas páginas** em `dashboard/pages/` (ou expandir as existentes):

##### Página 4: `dashboard/pages/relatorios_equipamento.py`
Título: "📊 Tendências por Equipamento e Frota"
Conteúdo obrigatório:
- Filtros: período (data início/fim), tipo de equipamento (Trator/Colheitadeira/Pulverizador)
- Gráficos (usar `dashboard/components/charts.py` ou Plotly):
  1. **Gráfico de barras**: Score médio por equipamento (3 barras coloridas por nível de risco)
  2. **Gráfico de pizza / donut**: Distribuição % de risco (BAIXO/MEDIO/ALTO) por frota
  3. **Tabela de ranking**: Top 5 equipamentos com maior % de risco ALTO
  4. **Cartões de KPIs**: total de operações, alertas críticos no período, score médio, tendência (↑/↓) vs período anterior
- Fonte dos dados: ler dos arquivos CSV em `data/agregados/` (produzidos pelo time de engenharia de dados) ou das views SQL (se Oracle online)

##### Página 5: `dashboard/pages/tendencias_regiao.py`
Título: "🗺️ Risco por Região e Gleba"
Conteúdo obrigatório:
- Filtros: estado (SP/MT/PR/etc.), cidade, tipo de solo
- Visualizações:
  1. **Mapa de calor por cidade** (tabela estilizada com cores: verde/amarelo/vermelho por score médio)
  2. **Gráfico de linha**: Tendência diária do score na região selecionada (últimos 30 dias)
  3. **Top 3 glebas de maior risco** na região (com justificativa: "chuva excessiva", "próximo a rio", etc.)
  4. **Alertas preventivos**: cards de recomendação por gleba (ex: "Gleba Sorriso/MT: suspender operação nos próximos 2 dias")

##### Página 6: `dashboard/pages/alertas_recomendacoes.py`
Título: "🚨 Alertas Preventivos e Recomendações"
Conteúdo obrigatório:
- Lista de **últimos 20 alertas ALTO** (tabela com: data, equipamento, cidade/gleba, score, nível, recomendação)
- **Critérios explícitos dos alertas** em painel lateral:
  - ALTO: score > 70 → "Suspender operação"
  - MÉDIO: score 31–70 → "Proceder com cautela + ajuste de rota"
  - BAIXO: score ≤ 30 → "Operação normal"
- **Botão de exportação CSV/PDF** dos alertas (CSV nativo Streamlit; PDF via `reportlab` ou `fpdf` se possível, senão salvar como HTML e imprimir)
- **Botão de silenciar/acknowledger** alerta (marcar como "visto pelo gestor")

#### 2. Aprimoramentos Visuais Gerais do Dashboard
- Em `dashboard/app.py` e componentes:
  - Adicionar **logo da Sompo + logo FIAP** no cabeçalho/canto superior
  - Criar tema dark padrão consistente (já tem base, padronizar todas as páginas)
  - Todos os números de score ter **cor por faixa** (verde ≤30, amarelo 31-70, vermelho >70)
  - Adicionar rodapé em todas as páginas: "AgroRisk AI · Challenge FIAP/Sompo · Sprint 4 · 2026"

#### 3. README.md Final (OBRIGATÓRIO para entrega)
Atualizar completamente o README raiz (em [README.md](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/README.md)) com:

**Seções obrigatórias:**
1. **Capa**: Nome do projeto + equipe + Challenge Sompo FIAP 2026
2. **Sumário Executivo** (1 parágrafo): o problema que resolve + valor para Sompo
3. **Evolução do Projeto nas 4 Sprints**:
   - Sprint 1: Entendimento do problema + desenho da arquitetura + User Stories
   - Sprint 2: Modelo de dados Oracle + MVP do modelo Random Forest
   - Sprint 3: Integração das fontes + API FastAPI + Dashboard Streamlit + Segurança
   - Sprint 4: Consolidação MVP + Refinamento código/modelo + Validação + Relatórios + Vídeo
4. **Arquitetura Consolidada** (texto + referência ao diagrama em `docs/arquitetura/`)
5. **Fluxo Ponta-a-Ponta** (passo a passo de 1 previsão: entrada IoT → Open-Meteo → validação → modelo → score → persistência → alerta)
6. **Instruções de Execução Completas**:
   - Pré-requisitos (Python 3.9+, Oracle XE opcional, variáveis .env)
   - Passo 1: clonar + venv + requirements.txt
   - Passo 2: `python setup_projeto.py --usuario`
   - Passo 3: terminal 1 → uvicorn backend.main:app
   - Passo 4: terminal 2 → streamlit run dashboard/app.py
   - Credenciais padrão dos 5 perfis
7. **Principais Decisões Técnicas Justificadas** (1 linha por):
   - Random Forest (vs XGBoost, Regressão)
   - Oracle (vs PostgreSQL)
   - FastAPI (vs Flask)
   - Streamlit (vs Dash/Power BI)
   - JWT + Bcrypt (vs Session Auth)
8. **Métricas Finais do Modelo**: acurácia, recall_ALTO, F1, MCC (colocar números reais do modelo treinado pela Ana)
9. **Diagrama de Arquitetura Final**: inserir imagem (referenciar o arquivo PNG/SVG em `docs/arquitetura/diagrama_final.png`)
10. **Link do Vídeo de Apresentação** (inserir espaço reservado: `[🎬 ASSISTA O VÍDEO](https://youtu.be/XXXXXXXXXXX)` — depois o grupo cola o link real do YouTube "não listado")
11. **Agradecimentos** + Licença

#### 4. Diagrama de Arquitetura Final
- Criar (ou atualizar) em `docs/arquitetura/diagrama_final.png` um diagrama visual mostrando:
  - Camada de apresentação (Streamlit + Swagger UI)
  - Camada API & Segurança (FastAPI, JWT, RBAC)
  - Camada de Serviços (Predição Random Forest, Persistência Oracle)
  - Camada de Integração (Sensores IoT, Open-Meteo, Validadores)
  - Camada de Dados (Oracle DB + arquivos CSV/pkl)
- Pode usar draw.io, Mermaid ou qualquer ferramenta. Exportar em PNG + também o código Mermaid em `docs/arquitetura/diagrama_final.mmd`

#### 5. Roteiro do Vídeo (5 minutos, narração humana)
Criar `docs/apresentacao/roteiro_video.md` com o roteiro cena-a-cena:

| Tempo | Cena | O que mostrar | O que falar (narração) |
|-------|------|---------------|------------------------|
| 0:00–0:30 | Abertura | Tela de abertura AgroRisk + logos FIAP/Sompo + nomes equipe | "Olá, nós somos o grupo AgroRisk AI e apresentamos nossa solução para o Challenge Sompo 2026..." |
| 0:30–1:15 | Problema | Infográfico: atolamento de colheitadeira + custos | "O problema que resolvemos é o atolamento de máquinas pesadas na agricultura. Cada ocorrência custa..." |
| 1:15–2:00 | Arquitetura | Mostrar o diagrama final (camadas) | "Nossa arquitetura em 5 camadas: apresentação, API/segurança, serviços, integração e dados..." |
| 2:00–3:30 | Demo Funcional | Rodar dashboard ao vivo: 1) Login admin → 2) Ler sensores IoT + clima real → 3) Calcular risco ALTO e MÉDIO → 4) Mostrar página de relatórios por equipamento → 5) Mostrar logs de auditoria | "Agora a demonstração prática: entramos com dados de Sorriso/MT após 85mm de chuva..." |
| 3:30–4:30 | Modelo & Métricas | Página Métricas do Modelo + prints de matriz confusão | "Nosso Random Forest atinge X% de acurácia com recall de Y% na classe ALTO..." |
| 4:30–5:00 | Encerramento + Conclusão | Telas finais: benefícios para Sompo + time + link GitHub | "Com isso, a Sompo reduz sinistralidade e passa de gestão reativa para preventiva. Obrigado!" |

#### 6. Documentação Complementar
- Atualizar os manuais em `docs/manuais/` com screenshots das novas páginas:
  - `manual_operador.md` → passo a passo da página Previsão de Risco (com prints)
  - `manual_gestor.md` → como usar as páginas de Tendências por Equipamento/Região
  - `manual_admin.md` → página admin + gestão de usuários + logs de auditoria
- Criar `docs/evidencias_validacao.md` com:
  - 5 casos de uso executados (ex: "Caso 1: Trator em Solo Argiloso após chuva → Risco ALTO")
  - Prints de tela das páginas novas
  - Resultado dos testes automatizados (rodar `pytest` e salvar o output)

---

### ✅ Critérios de Aceite
1. 3 novas páginas de dashboard criadas (Equipamento, Região, Alertas) com filtros + gráficos
2. README final com TODAS as 11 seções obrigatórias preenchidas
3. Diagrama de arquitetura final em PNG + Mermaid
4. Roteiro do vídeo de 5 minutos completo (tabela cena-a-cena)
5. Manuais atualizados com screenshots das telas finais
6. Evidências de validação em `docs/evidencias_validacao.md`

---

### 📁 Arquivos Alvo
- [dashboard/app.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/dashboard/app.py)
- [dashboard/components/charts.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/dashboard/components/charts.py)
- [dashboard/pages/admin.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/dashboard/pages/admin.py)
- [dashboard/pages/historico.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/dashboard/pages/historico.py)
- [README.md](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/README.md)
- [docs/arquitetura/arquitetura_geral.md](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/docs/arquitetura/arquitetura_geral.md)
