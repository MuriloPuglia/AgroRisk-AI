# Evidências de Validação e Entrega — AgroRisk AI (Sprint 3)

Este documento reúne o registro de evidências da solução integrada **AgroRisk AI** na **Sprint 3 (MVP)**, abrangendo banco de dados Oracle, modelo de Machine Learning, API FastAPI, Segurança (JWT/RBAC) e Dashboard Streamlit.

---

## 🗄️ Parte 1 — Banco de Dados Oracle & Engenharia de Dados

### 1.1 Tabelas Estruturadas no Oracle SQL Developer
![Oracle - Tabelas Criadas](./oracle_tabelas_criadas.png)
* Criação das tabelas relacionais `SENSORES_OPERACAO`, `ALERTAS` e `RISCO_OPERACIONAL` via scripts SQL com constraints de integridade, chaves primárias e estrangeiras.

### 1.2 Inserção e Carga de 300 Registros
![Oracle - Dados Inseridos](./oracle_dados_inseridos.png)
* Execução do script `sql/inserts_dados.sql` populando 300 operações e alertas balanceados entre as classes de risco.

### 1.3 Validação e Consistência das Queries Analíticas
![Oracle - Validação dos Dados](./oracle_validacao_dados.png)
* Consultas analíticas comprovando a segregação estatística de scores de risco e a rastreabilidade atuarial para a Sompo Seguros.

---

## 🤖 Parte 2 — Inteligência Artificial & Machine Learning (Random Forest)

### 2.1 Matriz de Confusão
![Matriz de Confusão](./matriz_confusao.png)
* **Acurácia de ~95.0%** no conjunto de teste independente (80/20 train/test split com estratificação).
* Validação cruzada (5-Fold CV) com média de **89.6%** e desvio padrão de ±4.0%.

### 2.2 Importância das Variáveis (Feature Importance)
![Importância das Variáveis](./importancia_variaveis.png)
* Identificação dos 3 fatores de maior peso na previsão:
  1. `distancia_agua` (distância de rios/lagos)
  2. `umidade_solo` (saturação)
  3. `declividade` e `chuva_72h`

### 2.3 Mapa de Correlação e Distribuição
![Mapa de Correlação](./mapa_correlacao.png)
![Distribuição do Risco](./distribuicao_risco.png)
* Correlação direta entre saturação hídrica profunda e incidência de atolamento de colheitadeiras e tratores pesados.

---

## 💻 Parte 3 — Dashboard Interativo (Streamlit)

### 3.1 Tela Inicial de Previsão de Risco com Sensores IoT
![Dashboard - Previsão de Risco](./dashboard_previsao_risco.png)
* Formulário dinâmico integrado com a API meteorológica Open-Meteo e simulador de telemetria IoT.

### 3.2 Cenário de Risco Crítico — ALTO (Score 98.9)
![Dashboard - Risco Alto](./dashboard_risco_alto.png)
* Solo saturado (86% umidade, 92mm de chuva e 77m da água). O sistema emite alerta vermelho e recomendação de **Operação Suspensa**.

### 3.3 Cenário Moderado — MÉDIO (Score 54.5)
![Dashboard - Risco Médio](./dashboard_risco_medio.png)
* Condições intermediárias. Recomendação de cautela e uso de esteiras.

### 3.4 Cenário Seguro — BAIXO (Score 2.0)
![Dashboard - Risco Baixo](./dashboard_risco_baixo.png)
* Solo seco e área plana. Operação liberada com segurança total.

### 3.5 Visão Geral do Dataset (Persona: Gestor)
![Dashboard - Visão Geral](./dashboard_visao_geral.png)
* Painel analítico de distribuição de frota, boxplots e cruzamentos de risco por solo.

### 3.6 Métricas Estatísticas do Modelo (Persona: Analista / Seguradora)
![Dashboard - Métricas do Modelo](./dashboard_metricas_modelo.png)
* Relatório completo com Precision, Recall, F1-Score e gráfico fold-a-fold da validação cruzada.

---

## 🔌 Parte 4 — API FastAPI, Segurança & Módulos Administrativos (Sprint 3)

* **Backend FastAPI**: Endpoints `/health` e `/risco` operando com inferência em tempo real e persistência automática.
* **Segurança JWT & RBAC**: Proteção de rotas, senhas em hash Bcrypt e logs de auditoria detalhados.
* **Painel Administrativo (`dashboard/pages/admin.py`)**: Gestão de usuários, auditoria de IPs e configurações globais.
