# Justificativa e Documentação do Modelo — AgroRisk-AI

## 1. Objetivo

O AgroRisk-AI utiliza um modelo de Machine Learning para classificar o nível de risco operacional em três classes:

- **ALTO**
- **MEDIO**
- **BAIXO**

O objetivo do modelo é apoiar a identificação preventiva de operações agrícolas com maior possibilidade de risco, utilizando variáveis ambientais, físicas e operacionais disponíveis no dataset.

A classe **ALTO** recebe atenção especial na avaliação porque um registro realmente ALTO classificado como BAIXO representa um erro crítico para o contexto de segurança operacional.

---

# 2. Dataset e preparação dos dados

O dataset utilizado no treinamento contém **300 registros**.

A distribuição das classes encontrada foi:

| Nível de risco | Quantidade | Percentual |
| -------------- | ---------: | ---------: |
| ALTO           |         99 |        33% |
| MEDIO          |        102 |        34% |
| BAIXO          |         99 |        33% |
| **Total**      |    **300** |   **100%** |

A distribuição é aproximadamente equilibrada entre as três classes. Portanto, não foi necessário realizar técnicas artificiais adicionais de balanceamento do dataset.

A divisão utilizada foi:

- **80% para treinamento**
- **20% para teste**
- divisão estratificada por classe
- `random_state = 42`

Assim, foram utilizados **240 registros para treinamento** e **60 registros para teste**.

A estratificação preserva a proporção das classes entre treinamento e teste.

---

# 3. Variáveis utilizadas

O modelo utiliza **11 variáveis preditoras**.

## Variáveis numéricas

1. `chuva_72h`
2. `umidade_solo`
3. `declividade`
4. `distancia_agua`
5. `temperatura`
6. `peso_equipamento`
7. `hora_operacao`
8. `historico_atolamentos`

## Variáveis categóricas

9. `equipamento`
10. `tipo_solo`
11. `tipo_pneu`

A variável `nivel_risco` é utilizada como variável-alvo (*target*) e não entra como atributo de entrada do modelo.

As variáveis representam diferentes aspectos da operação, incluindo condições climáticas, características físicas do terreno, condições do solo, proximidade da água, características do equipamento, horário de operação, histórico de atolamentos e tipo de pneu.

---

# 4. Escolha do algoritmo

O algoritmo escolhido foi o **Random Forest Classifier**.

O Random Forest combina diversas árvores de decisão para produzir uma classificação final. Essa abordagem é adequada ao problema porque o dataset contém variáveis numéricas e categóricas e pode apresentar relações não lineares e interações entre os fatores de risco.

Entre as características relevantes do Random Forest para este projeto estão:

- capacidade de representar relações não lineares;
- capacidade de modelar interações entre variáveis;
- suporte a classificação multiclasse;
- disponibilidade de importância das variáveis;
- possibilidade de utilizar `class_weight`;
- boa adequação a dados tabulares.

A escolha também considera a necessidade de interpretar quais variáveis tiveram maior participação nas decisões do modelo.

---

# 5. Comparação conceitual com outros algoritmos

## Regressão Logística

A Regressão Logística é uma alternativa clássica para classificação, porém possui uma estrutura mais simples e representa diretamente relações lineares entre os atributos e a resposta.

No AgroRisk-AI, fatores como umidade do solo, declividade, chuva acumulada e distância da água podem interagir de maneira não linear.

Por esse motivo, um modelo baseado em árvores é adequado ao comportamento esperado dos dados.

## XGBoost e Gradient Boosting

XGBoost e outros métodos de Gradient Boosting também são alternativas para dados tabulares e poderiam ser avaliados em trabalhos futuros.

Neste Sprint, foi utilizado Random Forest por sua capacidade de trabalhar com relações não lineares, sua interpretabilidade relativa, sua adequação ao tamanho atual do dataset e sua integração simples com a etapa de análise de importância das variáveis.

A seleção dos hiperparâmetros foi feita por busca sistemática, e não por escolha arbitrária.

---

# 6. Otimização dos hiperparâmetros

Foi utilizado **GridSearchCV** com validação cruzada de **5 folds**.

O espaço de busca utilizado foi exatamente:

```text
n_estimators:
[100, 200, 300]

max_depth:
[5, 10, 15, None]

min_samples_split:
[2, 5, 10]

min_samples_leaf:
[1, 2, 4]

class_weight:
["balanced", "balanced_subsample", None]
```

Isso resulta em:

```text
3 × 4 × 3 × 3 × 3 = 324 combinações
```

Com 5 folds, foram realizados **1.620 ajustes**.

O critério utilizado para selecionar a melhor configuração foi o **F1-score da classe ALTO**.

Essa escolha foi feita porque ALTO é a classe crítica do sistema e porque o objetivo da avaliação é reduzir principalmente o risco de uma operação realmente ALTO ser classificada como BAIXO.

---

# 7. Hiperparâmetros selecionados

Na execução final do modelo, o GridSearchCV selecionou:

```text
n_estimators = 100
max_depth = 10
min_samples_split = 2
min_samples_leaf = 1
class_weight = balanced
```

O melhor F1-score da classe ALTO obtido na validação cruzada foi:

```text
F1 ALTO médio no CV = 0.9700
```

O uso de:

```text
class_weight = balanced
```

faz com que o treinamento considere a distribuição das classes ao calcular os pesos utilizados pelo classificador.

Mesmo com o dataset aproximadamente equilibrado, essa configuração foi a que apresentou o melhor F1 para ALTO dentro da busca realizada.

---

# 8. Avaliação geral do modelo

Após a seleção dos hiperparâmetros, o modelo final foi avaliado no conjunto de teste com 60 registros.

Os resultados atuais foram:

| Métrica | Resultado |
| --- | ---: |
| Acurácia | **95,00%** |
| Precision — ALTO | **0,9524** |
| Recall — ALTO | **1,0000** |
| F1-score — ALTO | **0,9756** |
| MCC | **0,9254** |
| ROC AUC macro One-vs-Rest | **0,9840** |

O modelo apresentou **Recall de 100% para ALTO** no conjunto de teste utilizado.

---

# 9. Precision, Recall e F1-score por classe

A avaliação por classe apresentou:

| Classe | Precision | Recall | F1-score | Suporte |
| ------ | --------: | -----: | -------: | ------: |
| ALTO   | 0,95 | 1,00 | 0,98 | 20 |
| BAIXO  | 0,95 | 0,95 | 0,95 | 20 |
| MEDIO  | 0,95 | 0,90 | 0,92 | 20 |

A classe ALTO apresentou:

```text
Precision = 0,9524
Recall    = 1,0000
F1-score  = 0,9756
```

O Recall de 100% significa que, entre os registros realmente ALTO presentes no conjunto de teste, todos foram identificados pelo modelo como ALTO.

---

# 10. Importância do Recall de ALTO

No contexto do AgroRisk-AI, os erros podem representar situações diferentes.

## Falso BAIXO

Ocorre quando o risco real é **ALTO**, mas o modelo classifica o registro como **BAIXO**.

Esse é o erro mais crítico para o objetivo de prevenção, porque pode fazer com que uma operação de alto risco receba uma classificação de menor risco.

## Falso ALTO

Ocorre quando o registro real é BAIXO ou MEDIO, mas o modelo classifica a operação como ALTO.

Esse erro pode gerar um alerta preventivo adicional.

Por esse motivo, o projeto prioriza o acompanhamento do desempenho na classe ALTO, principalmente por meio de Recall e F1-score.

---

# 11. Análise de erros

A execução atual gerou a análise em:

```text
prints/analise_erros.md
```

No conjunto de teste utilizado, foram encontrados:

```text
Falsos BAIXO = 0
Falsos ALTO  = 1
```

Portanto:

- não foram identificadas operações realmente ALTO classificadas como BAIXO no conjunto de teste;
- foi identificado 1 registro classificado como ALTO cujo nível real era outra classe.

O pipeline registra os casos reais encontrados e não cria exemplos artificiais para atingir uma quantidade mínima.

A exigência de analisar de 5 a 10 falsos BAIXO e 5 falsos ALTO deve ser interpretada em conjunto com a disponibilidade de erros no conjunto de avaliação. Como o teste atual possui somente 60 registros e apresentou 0 falsos BAIXO e 1 falso ALTO, não é metodologicamente correto inventar ou duplicar exemplos.

---

# 12. Limitação da análise de erros

A ausência de falsos BAIXO no conjunto de teste não significa que esse tipo de erro não ocorrerá em novos dados.

O conjunto de teste utilizado possui apenas 60 registros. Assim, as métricas representam o comportamento do modelo sobre uma amostra específica.

Para uma aplicação real, recomenda-se:

- avaliar o modelo continuamente com novos dados;
- monitorar falsos BAIXO;
- revisar a calibração das probabilidades;
- reavaliar o desempenho após novas coletas;
- realizar novo treinamento quando houver quantidade suficiente de dados representativos.

A análise de erros gerada pelo pipeline também lista as variáveis dos registros classificados incorretamente e as variáveis de maior importância do modelo.

---

# 13. ROC AUC One-vs-Rest

O modelo calcula a curva ROC utilizando a estratégia **One-vs-Rest**, adequada para a classificação com três classes.

O resultado geral obtido foi:

```text
ROC AUC macro OVR = 0,9840
```

O gráfico é salvo em:

```text
prints/roc_auc.png
```

As métricas ROC AUC também são exportadas em:

```text
prints/roc_auc_metricas.csv
```

A análise ROC AUC complementa as métricas de classificação ao avaliar a capacidade discriminativa do modelo entre as classes.

---

# 14. Matthews Correlation Coefficient — MCC

Também foi calculado o **Matthews Correlation Coefficient (MCC)**.

O resultado obtido no conjunto de teste foi:

```text
MCC = 0,9254
```

O MCC complementa a análise de acurácia, precision, recall e F1 porque considera conjuntamente os acertos e erros das classificações.

Por isso, ele foi mantido como uma métrica adicional de avaliação do modelo.

---

# 15. Importância das variáveis

A execução final produziu as seguintes importâncias:

| Variável | Importância |
| --- | ---: |
| `distancia_agua` | 0,298145 |
| `umidade_solo` | 0,199464 |
| `declividade` | 0,165238 |
| `chuva_72h` | 0,140606 |
| `peso_equipamento` | 0,074937 |
| `historico_atolamentos` | 0,045717 |
| `tipo_solo` | 0,030598 |
| `temperatura` | 0,021570 |
| `hora_operacao` | 0,012192 |
| `equipamento` | 0,005902 |
| `tipo_pneu` | 0,005631 |

As maiores importâncias observadas foram:

1. `distancia_agua`
2. `umidade_solo`
3. `declividade`
4. `chuva_72h`

Esses valores representam a importância utilizada pelas árvores do Random Forest nas decisões do modelo.

**Importância de variável não representa causalidade.**

Por exemplo, uma maior importância de `distancia_agua` não significa, isoladamente, que essa variável seja a causa do risco. Ela indica sua contribuição relativa para as decisões do modelo no dataset utilizado.

O arquivo gerado pelo pipeline é:

```text
prints/feature_importance.csv
```

---

# 16. Limiar para alerta crítico

Além da classificação em três níveis, a função de predição utiliza a probabilidade prevista para a classe ALTO para definir um alerta crítico.

O limiar implementado é:

```text
P(ALTO) >= 60%
```

Assim, quando a probabilidade estimada para ALTO é igual ou superior a 60%, a função considera a condição como crítica e retorna o nível:

```text
ALTO
```

Esse limiar foi definido como uma regra de pós-processamento para priorizar situações em que existe uma probabilidade relevante de risco ALTO.

O valor pode ser reavaliado posteriormente com novos dados e validações de campo.

---

# 17. Predição de risco

A função `calcular_score_risco` utiliza o modelo treinado, os codificadores das variáveis categóricas e o codificador da variável-alvo.

Os principais componentes utilizados na predição são:

- probabilidades de ALTO, MEDIO e BAIXO;
- classe prevista pelo modelo;
- limiar de 60% para ALTO;
- cálculo de um score de risco.

A implementação também retorna uma recomendação operacional associada ao nível previsto.

Essa camada conecta a saída probabilística do modelo com a lógica de apoio à decisão do AgroRisk-AI.

---

# 18. Artefatos gerados

Após a execução do treinamento, os principais arquivos são armazenados em `models/` e `prints/`.

## Modelos e componentes

```text
models/modelo_random_forest.pkl
models/encoders.pkl
models/target_encoder.pkl
models/scaler.pkl
```

## Métricas e avaliação

```text
prints/classification_report.txt
prints/metricas_modelo.csv
prints/roc_auc.png
prints/roc_auc_metricas.csv
prints/feature_importance.csv
prints/falsos_baixo.csv
prints/falsos_alto.csv
prints/analise_erros.md
prints/melhores_hiperparametros.csv
```

Esses artefatos servem como evidência da execução do treinamento, avaliação, análise de erros e persistência do modelo.

---

# 19. Reprodutibilidade

O treinamento pode ser reproduzido utilizando:

```bash
python python/modelo_ml.py
```

Durante a execução, o pipeline realiza:

1. carregamento do dataset validado;
2. definição das variáveis preditoras;
3. separação entre atributos e variável-alvo;
4. divisão estratificada entre treinamento e teste;
5. pré-processamento;
6. execução do GridSearchCV;
7. seleção dos melhores hiperparâmetros;
8. treinamento do modelo final;
9. avaliação no conjunto de teste;
10. cálculo de precision, recall e F1-score;
11. cálculo do MCC;
12. cálculo do ROC AUC One-vs-Rest;
13. análise dos erros;
14. cálculo da importância das variáveis;
15. salvamento dos artefatos do modelo.

O uso de `random_state = 42` contribui para a reprodutibilidade da divisão e do treinamento.

---

# 20. Considerações finais

Na execução final documentada, o Random Forest apresentou:

- **95,00% de acurácia**;
- **100% de Recall para ALTO**;
- **0,9756 de F1-score para ALTO**;
- **0,9254 de MCC**;
- **0,9840 de ROC AUC macro One-vs-Rest**;
- **0 falsos BAIXO no conjunto de teste**;
- **1 falso ALTO no conjunto de teste**.

O GridSearchCV selecionou:

```text
n_estimators = 100
max_depth = 10
min_samples_split = 2
min_samples_leaf = 1
class_weight = balanced
```

com:

```text
F1 ALTO médio no CV = 0,9700
```

O resultado evidencia um bom desempenho do modelo no conjunto de teste utilizado, especialmente na identificação da classe ALTO.

Ao mesmo tempo, os resultados devem ser interpretados considerando o tamanho atual do dataset, que possui 300 registros, com 60 registros separados para teste.

A ausência de falsos BAIXO nessa amostra é um resultado observado no teste, mas não deve ser interpretada como garantia de ausência desse erro em novos dados.

O modelo deve ser utilizado como uma ferramenta de **apoio à decisão**, e não como substituto da avaliação operacional humana. A incorporação de novos dados reais, o monitoramento contínuo dos erros e o retreinamento periódico são importantes para verificar a manutenção do desempenho do sistema.

---

## Resumo da execução final

```text
Dataset: 300 registros

Treino: 240
Teste: 60

GridSearchCV:
324 combinações × 5 folds
1.620 ajustes

Melhores hiperparâmetros:
n_estimators = 100
max_depth = 10
min_samples_split = 2
min_samples_leaf = 1
class_weight = balanced

F1 ALTO no CV = 0,9700

Acurácia = 0,9500
Precision ALTO = 0,9524
Recall ALTO = 1,0000
F1 ALTO = 0,9756
MCC = 0,9254
ROC AUC macro OVR = 0,9840

Falsos BAIXO = 0
Falsos ALTO = 1

Modelo:
models/modelo_random_forest.pkl
```
