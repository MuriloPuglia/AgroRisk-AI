# Dicionário de Dados — AgroRisk AI

## 1. Visão Geral

A camada de dados do AgroRisk AI utiliza banco de dados Oracle para armazenar os dados das operações agrícolas, os resultados de risco calculados pelo modelo preditivo e os alertas gerados pelo sistema.

O banco é composto atualmente por três tabelas principais:

- `SENSORES_OPERACAO`: armazena os dados coletados ou simulados referentes às condições da operação agrícola.
- `RISCO_OPERACIONAL`: armazena os scores, classificações e recomendações de risco.
- `ALERTAS`: armazena os alertas associados às operações consideradas relevantes para acompanhamento.

A coluna `ID_OPERACAO` presente nas tabelas de risco e alertas permite relacionar os resultados à operação que os originou, garantindo rastreabilidade e integridade histórica.

---

## 2. Tabela `SENSORES_OPERACAO`

### Objetivo

Armazena os dados de entrada referentes às condições ambientais e operacionais utilizadas pelo sistema AgroRisk AI.

| Campo | Tipo | Descrição |
|---|---|---|
| `ID` | NUMBER | Identificador único da operação. Chave primária da tabela. |
| `EQUIPAMENTO` | VARCHAR2(100) | Nome ou identificação do equipamento agrícola. |
| `CHUVA_72H` | NUMBER | Volume acumulado de chuva nas últimas 72 horas. |
| `UMIDADE_SOLO` | NUMBER | Percentual de umidade do solo. |
| `DECLIVIDADE` | NUMBER | Declividade do terreno onde ocorre a operação. |
| `DISTANCIA_AGUA` | NUMBER | Distância da operação até o corpo d'água mais próximo. |
| `TEMPERATURA` | NUMBER | Temperatura registrada no momento da coleta. |
| `TIPO_SOLO` | VARCHAR2(50) | Classificação do tipo de solo, como arenoso, franco ou argiloso. |
| `TIPO_PNEU` | VARCHAR2(50) | Tipo de pneu ou sistema de tração utilizado pelo equipamento. |
| `DATA_COLETA` | TIMESTAMP | Data e horário em que os dados foram registrados. |
| `NIVEL_RISCO` | VARCHAR2(20) | Classificação de risco associada aos dados históricos: BAIXO, MEDIO ou ALTO. |

### Regras de Integridade

Foram implementadas constraints para impedir valores inconsistentes:

- `CHUVA_72H` deve ser maior ou igual a 0.
- `UMIDADE_SOLO` deve estar entre 0 e 100.
- `DECLIVIDADE` deve ser maior ou igual a 0.
- `DISTANCIA_AGUA` deve ser maior ou igual a 0.
- `TEMPERATURA` deve estar entre -50 e 60.
- `NIVEL_RISCO`, quando informado, deve ser `BAIXO`, `MEDIO` ou `ALTO`.

### Índices

Foram criados índices para melhorar consultas frequentes por:

- equipamento;
- data de coleta.

---

## 3. Tabela `RISCO_OPERACIONAL`

### Objetivo

Armazena os resultados das análises de risco realizadas pelo sistema.

| Campo | Tipo | Descrição |
|---|---|---|
| `ID` | NUMBER | Identificador único da análise de risco. Chave primária. |
| `EQUIPAMENTO` | VARCHAR2(100) | Equipamento associado à análise. |
| `SCORE_RISCO` | NUMBER | Score numérico de risco, entre 0 e 100. |
| `CLASSIFICACAO` | VARCHAR2(20) | Classificação resultante: BAIXO, MEDIO ou ALTO. |
| `RECOMENDACAO` | VARCHAR2(200) | Recomendação operacional associada ao resultado. |
| `DATA_ANALISE` | TIMESTAMP | Data e horário em que a análise foi registrada. |
| `ID_OPERACAO` | NUMBER | Identificador da operação que originou o resultado. Foreign Key para `SENSORES_OPERACAO(ID)`. |

### Regras de Integridade

- `SCORE_RISCO` deve estar entre 0 e 100.
- `CLASSIFICACAO` deve ser `BAIXO`, `MEDIO` ou `ALTO`.
- Quando `ID_OPERACAO` estiver preenchido, a operação correspondente deve existir em `SENSORES_OPERACAO`.

### Relacionamento

```text
SENSORES_OPERACAO.ID
          |
          +---- RISCO_OPERACIONAL.ID_OPERACAO
```

A Foreign Key utilizada é:

`FK_RISCO_OPERACAO`

Esse relacionamento permite identificar exatamente qual operação originou determinado score.

### Índices

Foram criados índices para consultas por:

- equipamento;
- score de risco;
- classificação;
- ID da operação.

---

## 4. Tabela `ALERTAS`

### Objetivo

Armazena alertas relacionados às operações agrícolas e aos riscos identificados.

| Campo | Tipo | Descrição |
|---|---|---|
| `ID` | NUMBER | Identificador único do alerta. Chave primária. |
| `EQUIPAMENTO` | VARCHAR2(100) | Equipamento relacionado ao alerta. |
| `NIVEL_ALERTA` | VARCHAR2(20) | Nível do alerta: BAIXO, MODERADO ou CRITICO. |
| `MENSAGEM` | VARCHAR2(300) | Descrição ou orientação associada ao alerta. |
| `DATA_ALERTA` | TIMESTAMP | Data e horário da geração do alerta. |
| `ID_OPERACAO` | NUMBER | Identificador da operação relacionada ao alerta. Foreign Key para `SENSORES_OPERACAO(ID)`. |
| `RECONHECIDO_POR` | VARCHAR2(128) | Subject do usuario GESTOR autenticado que fez o primeiro reconhecimento; nulo enquanto pendente. |
| `RECONHECIDO_EM` | TIMESTAMP WITH TIME ZONE | Data e hora definida pelo Oracle no primeiro reconhecimento; nulo enquanto pendente. |

### Regras de Integridade

O nível do alerta deve ser:

- `BAIXO`;
- `MODERADO`;
- `CRITICO`.

Quando `ID_OPERACAO` estiver preenchido, deve existir uma operação correspondente na tabela `SENSORES_OPERACAO`.

### Relacionamento

```text
SENSORES_OPERACAO.ID
          |
          +---- ALERTAS.ID_OPERACAO
```

A Foreign Key utilizada é:

`FK_ALERTA_OPERACAO`

### Índices

Foram criados índices para consultas por:

- equipamento;
- nível do alerta;
- data do alerta;
- ID da operação.

---

## 5. Relacionamentos entre as Tabelas

A estrutura implementada permite rastrear os resultados desde a coleta dos dados até a geração do risco e do alerta.

```text
                     SENSORES_OPERACAO
                     -----------------
                           ID
                            |
              +-------------+-------------+
              |                           |
              v                           v
      RISCO_OPERACIONAL                ALERTAS
      -----------------                -------
       ID_OPERACAO                    ID_OPERACAO
       SCORE_RISCO                    NIVEL_ALERTA
       CLASSIFICACAO                  MENSAGEM
       RECOMENDACAO
```

Assim, uma operação pode possuir resultados de risco e alertas vinculados ao seu identificador.

---

## 6. Integridade Histórica

Durante a Sprint 3 foi implementada a coluna `ID_OPERACAO` nas tabelas `RISCO_OPERACIONAL` e `ALERTAS`.

Essa alteração permite rastrear a origem dos resultados gerados pelo sistema.

Registros antigos, criados antes dessa implementação, podem possuir `ID_OPERACAO` nulo. Esses registros são tratados como dados legados e permanecem preservados para não alterar artificialmente o histórico.

Para os novos registros, as Foreign Keys garantem que um score ou alerta não possa apontar para uma operação inexistente.

---

## 7. Objetos de Banco Implementados

Além das tabelas, a camada de Engenharia de Dados possui os seguintes objetos.

### Constraints

Responsáveis por impedir a entrada de valores fora das regras estabelecidas.

### Índices

Responsáveis por otimizar consultas realizadas com frequência.

### Foreign Keys

Responsáveis pela integridade referencial entre operações, riscos e alertas.

### Procedures

- `SP_INSERIR_OPERACAO`
- `SP_INSERIR_RISCO`
- `SP_INSERIR_ALERTA`

As procedures são responsáveis pelas operações recorrentes de persistência no banco.

### Functions

- `FN_SCORE_MEDIO_EQUIPAMENTO`
- `FN_CONTAR_ALTO_RISCO`
- `FN_TAXA_RISCO_ALTO`
- `FN_ULTIMO_SCORE_EQUIPAMENTO`
- `FN_VALIDAR_OPERACAO`

As funções são utilizadas para cálculos e consultas reutilizáveis.

### Views

- `VW_ALERTAS_CRITICOS`
- `VW_DASHBOARD_RISCO`
- `VW_RESUMO_SENSORES`
- `VW_RISCO_EQUIPAMENTOS`
- `VW_ULTIMO_RISCO_EQUIPAMENTO`

As views fornecem informações já estruturadas para análises, relatórios e consumo pelo dashboard.

---

## 8. Pipelines de Dados

A camada de Engenharia de Dados possui três pipelines em Python.

### `etl_validacao.py`

Responsável por verificar a qualidade dos dados armazenados.

O pipeline verifica:

- sensores com valores inválidos;
- scores fora do intervalo permitido;
- classificações inválidas;
- níveis de alerta inválidos;
- registros com dados obrigatórios nulos.

### `etl_agregacao.py`

Responsável por consolidar os dados de risco para análises e relatórios.

O pipeline calcula:

- quantidade total de análises;
- score médio;
- menor score;
- maior score;
- total de registros de alto risco;
- resumo por equipamento;
- distribuição por classificação.

### `etl_auditoria.py`

Responsável por verificar a integridade histórica e referencial dos registros.

O pipeline verifica:

- quantidade de operações armazenadas;
- quantidade de scores;
- quantidade de alertas;
- registros antigos sem `ID_OPERACAO`;
- riscos órfãos;
- alertas órfãos;
- registros com datas nulas.

Os testes realizados apresentaram:

```text
Riscos orfaos: 0
Alertas orfaos: 0
Registros com data nula: 0
STATUS: OK
Integridade historica validada.
```

---

## 9. Integração com as Demais Camadas

O fluxo previsto é:

```text
Fontes de Dados
      |
      v
Backend
      |
      v
SENSORES_OPERACAO
      |
      v
Modelo de Machine Learning
      |
      v
Score de Risco
      |
      +--------------------+
      |                    |
      v                    v
RISCO_OPERACIONAL       ALERTAS
      |
      v
Dashboard
```

A Engenharia de Dados fornece ao Backend estruturas de persistência, integridade e consulta.

O Backend é responsável por orquestrar o fluxo entre entrada de dados, banco e modelo preditivo.

---

## 10. Considerações Finais

A camada de Engenharia de Dados da Sprint 3 foi estruturada para oferecer:

- persistência dos dados;
- validação de integridade;
- integridade referencial;
- rastreabilidade histórica;
- consultas otimizadas;
- procedures reutilizáveis;
- functions reutilizáveis;
- views analíticas;
- pipelines de validação;
- pipelines de agregação;
- pipelines de auditoria.

A estrutura implementada prepara o banco Oracle para integração com o Backend, o modelo preditivo e o dashboard do AgroRisk AI.
