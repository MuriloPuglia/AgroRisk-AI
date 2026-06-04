# Evidências da Sprint 2 — AgroRisk AI

---

## Parte 1 — Banco de Dados Oracle

### PRINT 1 — Tabelas criadas no Oracle SQL Developer

![Oracle - Tabelas Criadas](./oracle_tabelas_criadas.png)

Criação das tabelas `SENSORES_OPERACAO`, `ALERTAS` e `RISCO_OPERACIONAL` via `sql/create_tables.sql` no Oracle SQL Developer (oracle.fiap.com.br).

### PRINT 2 — Dados inseridos

![Oracle - Dados Inseridos](./oracle_dados_inseridos.png)

Execução do script `sql/inserts_dados.sql` — inserção dos registros nas tabelas `SENSORES_OPERACAO`, `ALERTAS` e `RISCO_OPERACIONAL`.

### PRINT 3 — Validação dos dados

![Oracle - Validação dos Dados](./oracle_validacao_dados.png)

Consultas de validação executadas via `sql/consultas_validacao.sql` — verificação da consistência dos dados inseridos por nível de risco.

---

## Parte 2 — Dashboard Streamlit

### PRINT 4 — Previsão de Risco — formulário vazio

![Dashboard - Previsão de Risco](./dashboard_previsao_risco.png)

Tela inicial da persona Operador. Formulário de entrada com dados da operação, painel de sensores IoT e tabela de referência rápida dos fatores de risco antes do cálculo.

### PRINT 5 — Previsão de Risco — cenário ALTO (score 98.9)

![Dashboard - Risco Alto](./dashboard_risco_alto.png)

Cenário crítico: sensores IoT com umidade 86%, chuva 92mm, distância 77m, declividade 17°. Modelo retornou **RISCO ALTO** com score 98.9/100, probabilidade ALTO: 97.7%. Recomendação: operação suspensa.

### PRINT 6 — Previsão de Risco — cenário MÉDIO (score 54.5)

![Dashboard - Risco Médio](./dashboard_risco_medio.png)

Cenário moderado: umidade 60%, chuva 70mm, distância 122m, declividade 6°. Modelo retornou **RISCO MÉDIO** com score 54.5/100, probabilidade MÉDIO: 86.7%. Recomendação: prosseguir com cautela.

### PRINT 7 — Previsão de Risco — cenário BAIXO (score 2.0)

![Dashboard - Risco Baixo](./dashboard_risco_baixo.png)

Cenário seguro: umidade 32%, chuva 12mm, distância 728m, declividade 2°. Modelo retornou **RISCO BAIXO** com score 2.0/100, probabilidade BAIXO: 95.9%. Recomendação: condições favoráveis.

### PRINT 8 — Visão Geral do Dataset (Persona: Gestor)

![Dashboard - Visão Geral](./dashboard_visao_geral.png)

Painel analítico para o gestor. Exibe: 300 registros com distribuição balanceada (99 ALTO / 102 MÉDIO / 99 BAIXO), distribuição por nível de risco, boxplot de umidade do solo por classe, risco por tipo de solo e scatter chuva vs. distância da água — evidenciando a separação visual entre os três níveis.

### PRINT 9 — Métricas do Modelo (Persona: Analista)

![Dashboard - Métricas do Modelo](./dashboard_metricas_modelo.png)

Página de validação estatística completa: acurácia 95.0% no teste, média CV 89.6% (5-fold), desvio padrão ±4.0%, 240 registros de treino. Exibe matriz de confusão, importância das variáveis (top 3: distancia_agua, umidade_solo, declividade), relatório de classificação completo (precision/recall/F1 por classe) e gráfico de validação cruzada com resultado por fold (melhor: 93.8%, pior: 83.3%).

---

## Parte 3 — Modelo de Machine Learning (Random Forest)

Os gráficos abaixo foram gerados automaticamente pelo script `python/modelo_ml.py`
após o treinamento do modelo com o dataset padronizado (`data/dataset_agrorisk.csv`).

### PRINT 10 — Matriz de Confusão

![Matriz de Confusão](./matriz_confusao.png)

Resultado: acurácia de **~95%** no conjunto de teste (80/20 split).
Classes: BAIXO, MEDIO, ALTO.

### PRINT 11 — Importância das Variáveis

![Importância das Variáveis](./importancia_variaveis.png)

Variáveis com maior impacto no modelo: `distancia_agua`, `umidade_solo` e `chuva_72h`.
Destaque em vermelho para variáveis com importância relativa acima de 10%.

### PRINT 12 — Mapa de Correlação

![Mapa de Correlação](./mapa_correlacao.png)

Correlações entre variáveis numéricas do dataset.
`umidade_solo` e `chuva_72h` apresentam correlação positiva com `ocorrencia_atolamento`.

### PRINT 13 — Distribuição do Risco

![Distribuição do Risco](./distribuicao_risco.png)

Distribuição balanceada entre as três classes (~33% cada).
Gráfico à direita mostra a relação entre tipo de solo e nível de risco — solo argiloso concentra a maioria dos registros de risco ALTO.
