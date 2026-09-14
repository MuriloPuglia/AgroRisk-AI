# Prompt Sprint 4 — Ana Beatriz Grião Mariano (RM570058)
## Engenharia de Dados & Modelo Preditivo | Entrega: 28/09/2026

---

### 🎯 Missão
Ajustar, validar e justificar o pipeline de dados + o modelo Random Forest para que ele seja a referência técnica da entrega. Garantir tratamento de inconsistências, métricas de qualidade completas e views analíticas SQL prontas para os relatórios/dashboards.

---

### 📋 Tarefas Obrigatórias (conforme requisitos da Sprint 4)

#### 1. Refinamento dos Pipelines de Dados
- Em `data/pipeline/etl_validacao.py`:
  - Adicionar **detecção e tratamento de duplicatas** (antes do INSERT no Oracle)
  - Adicionar **imputação de dados faltantes**:
    - Numéricos: média da janela de 7 dias ou mediana do dataset
    - Categóricos: moda ou valor padrão ("desconhecido")
  - Gerar relatório em texto/CSV do resultado da validação (quantos nulos corrigidos, duplicatas removidas, outliers tratados)
- Em `data/pipeline/etl_agregacao.py`:
  - Criar função que agrupa operações por **equipamento**, por **tipo_solo** e por **faixa_de_score** (0-30, 31-70, 71-100)
  - Exportar agregados para CSV em `data/agregados/` (criar pasta se não existir)
- Em `data/pipeline/etl_auditoria.py`:
  - Rastrear **data_ingestao**, **origem**, **hash_registro** (SHA-256 dos campos de entrada) para cada operação
  - Permitir auditoria de alterações: "quem inseriu, quando, qual versão do dado"

#### 2. Ajuste Final do Modelo Preditivo (`python/modelo_ml.py`)
- **Tuning de hiperparâmetros** do Random Forest (usar GridSearchCV ou RandomizedSearchCV):
  - Testar faixas: `n_estimators` [100, 200, 300], `max_depth` [5, 10, 15, None], `min_samples_split` [2, 5, 10], `min_samples_leaf` [1, 2, 4], `class_weight` ["balanced", "balanced_subsample", None]
  - Justificar a escolha final com base em **F1-score da classe ALTO** (classe crítica, o pior erro é um "falso seguro")
- **Métricas completas de avaliação**:
  - Além da acurácia, reportar **precision, recall e F1 para cada classe** (ALTO/MEDIO/BAIXO)
  - Destacar o **recall da classe ALTO** (quantos atolamentos reais o modelo capturaria)
  - Plotar curva ROC AUC (one-vs-rest para 3 classes) e salvar em `prints/roc_auc.png`
  - Calcular **Matthews Correlation Coefficient (MCC)** como métrica geral robusta a desbalanceamento
- **Análise de erros**:
  - Identificar 5–10 casos de "falso BAIXO" (modelo disse BAIXO mas era ALTO) e 5 casos de "falso ALTO"
  - Listar padrões: variáveis que mais contribuem para os erros
  - Sugerir ações para reduzi-los (novas features? limiares de pós-processamento?)
- **Re-treinar** e salvar os artefatos finais em `models/`
- **Documentar justificativas** em um novo arquivo: `docs/modelo_justificativa.md` contendo:
  - Por que Random Forest e não outro algoritmo (logistic regression, XGBoost, etc.)
  - Por que as features selecionadas são as 11 corretas
  - Qual limiar de probabilidade usar para disparar alerta crítico (ex: `prob_alto > 60%`)

#### 3. Views Analíticas SQL para Relatórios (`sql/04_views_analiticas.sql`)
Criar ou refinar as views abaixo (todas devem rodar no Oracle e retornar dados prontos para dashboard):
1. **VW_RISCO_POR_EQUIPAMENTO** → total_operacoes, pct_alto, pct_medio, pct_baixo, score_medio por equipamento
2. **VW_RISCO_POR_REGIAO** → mesmos indicadores, agrupados por cidade/gleba (usar campo de região em SENSORES_OPERACAO ou JOIN com tabela auxiliar)
3. **VW_RISCO_POR_TIPO_OPERACAO** → por tipo_solo × tipo_pneu × equipamento
4. **VW_TENDENCIA_DIARIA** → data, qtd_operacoes, score_medio, qtd_alertas_altos (para gráfico de linha temporal)
5. **VW_TOP10_ALERTAS_CRITICOS** → últimos 10 alertas ALTO com equipamento, score, data, recomendação

#### 4. Qualidade do Dataset
- Revisar `data/dataset_agrorisk.csv` e `data/risco_operacional_200_dados.csv`:
  - Garantir distribuição equilibrada das classes (ou justificar desbalanceamento)
  - Verificar que nenhum valor está fora dos limites físicos
  - Adicionar um campo `regiao` ou `cidade_gleba` (para filtros de região no dashboard)

---

### ✅ Critérios de Aceite
1. `python python/modelo_ml.py` roda do início ao fim sem erros e regenera modelos/prints
2. Pelo menos 3 métricas além da acurácia são reportadas (recall_ALTO, F1, MCC)
3. Justificativa do modelo está em `docs/modelo_justificativa.md` (mínimo 2 páginas)
4. 5 views SQL criadas/atualizadas em `sql/04_views_analiticas.sql` e comentadas
5. ETLs produzem relatório de qualidade (nulos corrigidos, duplicatas removidas)
6. Agregados CSV existem em `data/agregados/`

---

### 📁 Arquivos Alvo
- [python/modelo_ml.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/python/modelo_ml.py)
- [data/pipeline/etl_validacao.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/data/pipeline/etl_validacao.py)
- [data/pipeline/etl_agregacao.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/data/pipeline/etl_agregacao.py)
- [data/pipeline/etl_auditoria.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/data/pipeline/etl_auditoria.py)
- [sql/04_views_analiticas.sql](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/sql/04_views_analiticas.sql)
- [data/dataset_agrorisk.csv](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/data/dataset_agrorisk.csv)
