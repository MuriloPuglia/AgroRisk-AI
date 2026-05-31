# Evidências da Sprint 2 — AgroRisk AI

---

## Parte 1 — Banco de Dados Oracle

### PRINT 1 — Tabelas criadas
<img width="375" height="196" alt="1 - Tabelas Criadas" src="https://github.com/user-attachments/assets/5499f104-f5af-4135-b7d8-bd764ce17160" />

### PRINT 2 — 200 dados inseridos
<img width="371" height="167" alt="2 - 200 dados inseridos" src="https://github.com/user-attachments/assets/ad5ca367-89e4-4197-b011-7aa490de3399" />

### PRINT 3 — Visualização dos dados
<img width="1041" height="334" alt="3 - visualização dos dados" src="https://github.com/user-attachments/assets/99c4bfdf-9ac5-4ac1-83fe-c7c3422a1bb8" />

### PRINT 4 — Validação dos riscos
<img width="396" height="213" alt="4 - validação dos riscos" src="https://github.com/user-attachments/assets/1dd6ea42-5396-4f24-b9de-c16637c35e0c" />

---

## Parte 2 — Modelo de Machine Learning (Random Forest)

Os gráficos abaixo foram gerados automaticamente pelo script `python/modelo_ml.py`
após o treinamento do modelo com o dataset padronizado (`data/dataset_agrorisk.csv`).

### PRINT 5 — Matriz de Confusão

![Matriz de Confusão](./matriz_confusao.png)

Resultado: acurácia de **~95%** no conjunto de teste (80/20 split).
Classes: BAIXO, MEDIO, ALTO.

### PRINT 6 — Importância das Variáveis

![Importância das Variáveis](./importancia_variaveis.png)

Variáveis com maior impacto no modelo: `distancia_agua`, `umidade_solo` e `chuva_72h`.
Destaque em vermelho para variáveis com importância relativa acima de 10%.

### PRINT 7 — Mapa de Correlação

![Mapa de Correlação](./mapa_correlacao.png)

Correlações entre variáveis numéricas do dataset.
`umidade_solo` e `chuva_72h` apresentam correlação positiva com `ocorrencia_atolamento`.

### PRINT 8 — Distribuição do Risco

![Distribuição do Risco](./distribuicao_risco.png)

Distribuição balanceada entre as três classes (~33% cada).
Gráfico à direita mostra a relação entre tipo de solo e nível de risco — solo argiloso concentra a maioria dos registros de risco ALTO.
