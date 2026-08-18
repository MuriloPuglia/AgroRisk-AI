# Engenharia de Dados — AgroRisk AI

## Visão Geral

A camada de Engenharia de Dados do AgroRisk AI é responsável pela persistência, integridade, rastreabilidade e validação dos dados utilizados pelo sistema.

Durante a Sprint 3 foram implementadas melhorias no banco Oracle e pipelines Python para preparação, validação, agregação e auditoria dos dados.

---

## Estrutura

```text
sql/
├── 01_otimizacao_schema.sql
├── 02_procedures.sql
├── 03_funcoes.sql
├── 04_views_analiticas.sql
├── 05_queries_dashboard.sql
└── 06_manutencao.sql

data/pipeline/
├── etl_validacao.py
├── etl_agregacao.py
└── etl_auditoria.py

docs/
├── dicionario_dados.md
├── modelo_relacional.md
└── queries_uso_comum.md
```

---

## Observação sobre arquivos anteriores

Os arquivos abaixo já faziam parte do projeto em etapas anteriores:

- `sql/create_tables.sql`
- `sql/inserts_dados.sql`
- `sql/consultas_validacao.sql`

Eles foram mantidos no repositório para preservar o histórico do projeto.

Os arquivos numerados de `01` a `06` correspondem às implementações e evoluções realizadas na camada de Engenharia de Dados durante a Sprint 3.

A estrutura efetivamente utilizada e validada na Sprint 3 está documentada em:

- `docs/dicionario_dados.md`
- `docs/modelo_relacional.md`
- `docs/queries_uso_comum.md`

---

## Banco de Dados

O projeto utiliza Oracle Database e possui três tabelas principais:

- `SENSORES_OPERACAO`
- `RISCO_OPERACIONAL`
- `ALERTAS`

A coluna `ID_OPERACAO` permite relacionar os resultados de risco e alertas à operação que os originou.

---

## Pipelines

### Validação

```bash
python data/pipeline/etl_validacao.py
```

Verifica inconsistências e valores inválidos.

### Agregação

```bash
python data/pipeline/etl_agregacao.py
```

Gera informações consolidadas de risco.

### Auditoria

```bash
python data/pipeline/etl_auditoria.py
```

Verifica registros legados, integridade referencial e rastreabilidade histórica.

---

## Configuração Oracle

As credenciais são obtidas por variáveis de ambiente:

```text
ORACLE_USER
ORACLE_PASSWORD
ORACLE_DSN
```

Nenhuma senha foi armazenada diretamente no código.

---

## Documentação

Informações detalhadas estão disponíveis em:

- `docs/dicionario_dados.md`
- `docs/modelo_relacional.md`
- `docs/queries_uso_comum.md`

---

## Integração

O fluxo esperado é:

```text
Fontes de Dados
      ↓
Backend
      ↓
Oracle
      ↓
Modelo de Machine Learning
      ↓
Score / Alertas
      ↓
Dashboard
```

A camada de Engenharia de Dados fornece as estruturas de persistência, integridade, consulta e auditoria utilizadas pelas demais partes do sistema.
