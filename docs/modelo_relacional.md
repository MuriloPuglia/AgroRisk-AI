# Modelo Relacional — AgroRisk AI

## 1. Visão Geral

O modelo relacional do AgroRisk AI foi estruturado para armazenar os dados das operações agrícolas e manter a rastreabilidade dos resultados de risco e dos alertas gerados pelo sistema.

O banco utiliza três tabelas principais:

- `SENSORES_OPERACAO`
- `RISCO_OPERACIONAL`
- `ALERTAS`

A tabela `SENSORES_OPERACAO` representa a operação de origem. As tabelas `RISCO_OPERACIONAL` e `ALERTAS` utilizam o campo `ID_OPERACAO` para relacionar seus registros à operação correspondente.

---

## 2. Diagrama Relacional

```mermaid
erDiagram

    SENSORES_OPERACAO ||--o{ RISCO_OPERACIONAL : "gera"
    SENSORES_OPERACAO ||--o{ ALERTAS : "possui"

    SENSORES_OPERACAO {
        NUMBER ID PK
        VARCHAR2 EQUIPAMENTO
        NUMBER CHUVA_72H
        NUMBER UMIDADE_SOLO
        NUMBER DECLIVIDADE
        NUMBER DISTANCIA_AGUA
        NUMBER TEMPERATURA
        VARCHAR2 TIPO_SOLO
        VARCHAR2 TIPO_PNEU
        TIMESTAMP DATA_COLETA
        VARCHAR2 NIVEL_RISCO
    }

    RISCO_OPERACIONAL {
        NUMBER ID PK
        VARCHAR2 EQUIPAMENTO
        NUMBER SCORE_RISCO
        VARCHAR2 CLASSIFICACAO
        VARCHAR2 RECOMENDACAO
        TIMESTAMP DATA_ANALISE
        NUMBER ID_OPERACAO FK
    }

    ALERTAS {
        NUMBER ID PK
        VARCHAR2 EQUIPAMENTO
        VARCHAR2 NIVEL_ALERTA
        VARCHAR2 MENSAGEM
        TIMESTAMP DATA_ALERTA
        NUMBER ID_OPERACAO FK
        VARCHAR2 RECONHECIDO_POR
        TIMESTAMP_TZ RECONHECIDO_EM
    }
```

---

## 3. Tabela `SENSORES_OPERACAO`

A tabela `SENSORES_OPERACAO` representa a origem dos dados utilizados pelo AgroRisk AI.

Cada registro contém informações referentes às condições ambientais e operacionais de uma determinada operação agrícola.

### Chave Primária

`ID`

O campo identifica de forma única cada operação armazenada no banco.

### Principais dados armazenados

- equipamento;
- chuva acumulada;
- umidade do solo;
- declividade;
- distância da água;
- temperatura;
- tipo de solo;
- tipo de pneu;
- data da coleta;
- nível de risco histórico.

---

## 4. Tabela `RISCO_OPERACIONAL`

A tabela `RISCO_OPERACIONAL` armazena os resultados das análises de risco.

Cada registro pode armazenar:

- score de risco;
- classificação;
- recomendação;
- equipamento;
- data da análise;
- identificação da operação de origem.

### Chave Primária

`ID`

### Chave Estrangeira

`ID_OPERACAO`

Referência:

```text
RISCO_OPERACIONAL.ID_OPERACAO
                |
                v
SENSORES_OPERACAO.ID
```

Constraint utilizada:

`FK_RISCO_OPERACAO`

Essa relação permite identificar qual conjunto de dados de entrada originou determinado resultado de risco.

---

## 5. Tabela `ALERTAS`

O estado de reconhecimento e armazenado nos campos opcionais `RECONHECIDO_POR` (subject do GESTOR) e `RECONHECIDO_EM` (horario Oracle). Ambos permanecem nulos enquanto nao reconhecido; o primeiro reconhecimento e preservado. Para schemas existentes, aplicar `sql/07_migracao_reconhecimento_alertas.sql`.

A tabela `ALERTAS` armazena os alertas gerados para as operações monitoradas.

Cada registro possui:

- equipamento;
- nível do alerta;
- mensagem;
- data do alerta;
- identificação da operação relacionada.

### Chave Primária

`ID`

### Chave Estrangeira

`ID_OPERACAO`

Referência:

```text
ALERTAS.ID_OPERACAO
        |
        v
SENSORES_OPERACAO.ID
```

Constraint utilizada:

`FK_ALERTA_OPERACAO`

Essa relação permite identificar exatamente qual operação está associada ao alerta.

---

## 6. Relacionamentos

### `SENSORES_OPERACAO` → `RISCO_OPERACIONAL`

Uma operação armazenada em `SENSORES_OPERACAO` pode estar associada a registros de análise de risco.

A relação é realizada através de:

```text
SENSORES_OPERACAO.ID
        =
RISCO_OPERACIONAL.ID_OPERACAO
```

---

### `SENSORES_OPERACAO` → `ALERTAS`

Uma operação também pode possuir alertas associados.

A relação é realizada através de:

```text
SENSORES_OPERACAO.ID
        =
ALERTAS.ID_OPERACAO
```

---

## 7. Integridade Referencial

Foram criadas duas Foreign Keys para garantir a integridade dos relacionamentos.

### Risco Operacional

```sql
FOREIGN KEY (ID_OPERACAO)
REFERENCES SENSORES_OPERACAO(ID)
```

Constraint:

`FK_RISCO_OPERACAO`

### Alertas

```sql
FOREIGN KEY (ID_OPERACAO)
REFERENCES SENSORES_OPERACAO(ID)
```

Constraint:

`FK_ALERTA_OPERACAO`

Com essas regras, novos registros que informem um `ID_OPERACAO` precisam referenciar uma operação existente.

---

## 8. Rastreabilidade Histórica

A utilização de `ID_OPERACAO` foi adicionada durante a Sprint 3 para melhorar a rastreabilidade dos dados.

Antes dessa implementação, os registros eram associados principalmente pelo nome do equipamento.

Esse tipo de associação não era suficiente para identificar com precisão qual operação havia originado cada resultado, pois um mesmo equipamento pode possuir várias operações registradas.

Com `ID_OPERACAO`, o fluxo passa a ser:

```text
SENSORES_OPERACAO
ID = 100
        |
        +-----------------------+
        |                       |
        v                       v
RISCO_OPERACIONAL            ALERTAS
ID_OPERACAO = 100            ID_OPERACAO = 100
```

Dessa forma, é possível rastrear os dados desde a operação original até os resultados gerados posteriormente.

---

## 9. Registros Legados

Alguns registros foram inseridos antes da criação da coluna `ID_OPERACAO`.

Por esse motivo, registros históricos podem apresentar:

```text
ID_OPERACAO = NULL
```

Esses registros são considerados dados legados.

Eles foram preservados para evitar alteração artificial do histórico existente.

Os pipelines de auditoria diferenciam registros legados de registros órfãos.

---

## 10. Fluxo dos Dados no Modelo Relacional

O fluxo esperado da informação é:

```text
Dados ambientais e operacionais
              |
              v
      SENSORES_OPERACAO
              |
              | ID da operação
              v
      Análise do modelo
              |
              v
      RISCO_OPERACIONAL
              |
              +------> ALERTAS
              |
              v
           Dashboard
```

A camada de Engenharia de Dados é responsável por garantir que os dados armazenados nesse fluxo permaneçam consistentes, rastreáveis e disponíveis para as demais camadas do AgroRisk AI.

---

## 11. Benefícios da Estrutura

O modelo relacional implementado oferece:

- identificação única das operações;
- rastreabilidade entre entrada e resultado;
- integridade referencial através de Foreign Keys;
- preservação do histórico;
- suporte a auditoria;
- facilidade de consulta;
- suporte ao Backend;
- suporte ao Dashboard;
- organização dos resultados do modelo preditivo.

---

## 12. Considerações Finais

O modelo relacional da Sprint 3 evoluiu a estrutura construída nas etapas anteriores, adicionando mecanismos de integridade e rastreabilidade.

A inclusão de `ID_OPERACAO` permite relacionar os dados de sensores aos scores e alertas, reduzindo ambiguidades e preparando o banco Oracle para o fluxo integrado do AgroRisk AI.
