# Prompt para Pessoa 2: Engenharia de Dados

## Contexto do Projeto

Você está trabalhando no **AgroRisk AI**, um sistema de previsão de risco de atolamento de máquinas agrícolas. O projeto já possui:
- Banco Oracle com 3 tabelas criadas (`SENSORES_OPERACAO`, `ALERTAS`, `RISCO_OPERACIONAL`)
- 300 registros simulados inseridos via SQL
- Modelo Random Forest treinado e salvando previsões
- Dashboard Streamlit consumindo dados do CSV

## Sua Responsabilidade: Engenharia de Dados & Pipelines

Você é responsável por **consolidar e otimizar a camada de dados**, criando pipelines de integridade, scripts de validação, procedures e queries analíticas para alimentar dashboards e relatórios.

---

## Objetivos da Sprint 3

1. **Otimizar o schema do banco** com índices e constraints
2. **Criar procedures e funções** Oracle para operações recorrentes
3. **Desenvolver pipeline de validação** de integridade histórica
4. **Implementar queries analíticas** para dashboards e relatórios
5. **Criar scripts de ETL** para carga incremental de dados
6. **Documentar o dicionário de dados** completo

---

## Estrutura de Diretórios Atual

```
AgroRisk-AI/
├── sql/
│   ├── create_tables.sql         # DDL das tabelas (já existe)
│   ├── inserts_dados.sql         # 300 INSERTs (já existe)
│   └── consultas_validacao.sql   # Queries simples (já existe)
├── data/
│   └── dataset_agrorisk.csv      # Dataset ML
├── models/                        # Modelos ML serializados
└── dashboard/                     # Dashboard Streamlit
```

---

## Estrutura de Diretórios a Criar

```
AgroRisk-AI/
├── sql/
│   ├── create_tables.sql              # (já existe)
│   ├── inserts_dados.sql              # (já existe)
│   ├── consultas_validacao.sql        # (já existe)
│   ├── 01_otimizacao_schema.sql       # VOCÊ CRIARÁ ESTE
│   ├── 02_procedures.sql              # VOCÊ CRIARÁ ESTE
│   ├── 03_funcoes.sql                 # VOCÊ CRIARÁ ESTE
│   ├── 04_views_analiticas.sql        # VOCÊ CRIARÁ ESTE
│   ├── 05_queries_dashboard.sql       # VOCÊ CRIARÁ ESTE
│   └── 06_manutencao.sql              # VOCÊ CRIARÁ ESTE
│
├── data/
│   └── pipeline/                      # VOCÊ CRIARÁ ESTA PASTA
│       ├── etl_validacao.py          # Pipeline de validação
│       ├── etl_agregacao.py          # Pipeline de agregação
│       └── etl_auditoria.py          # Pipeline de auditoria
│
└── docs/                              # VOCÊ CRIARÁ ESTA PASTA
    ├── dicionario_dados.md           # Dicionário completo
    ├── modelo_relacional.md          # Diagrama e explicação
    └── queries_uso_comum.md          # Cookbook de queries
```

---

## Tarefas Detalhadas

### 1. Otimização do Schema do Banco

**Arquivo: `sql/01_otimizacao_schema.sql`**

```sql
-- ========================================================================
-- AgroRisk AI - Otimização do Schema do Banco de Dados
-- Arquivo: sql/01_otimizacao_schema.sql
-- Objetivo: Adicionar índices, constraints e otimizações de performance
-- ========================================================================

-- ─── 1. CONSTRAINTS PRIMÁRIAS E ÚNICAS ──────────────────────────────────

-- Adicionar PK em SENSORES_OPERACAO (se não existir)
ALTER TABLE SENSORES_OPERACAO 
ADD CONSTRAINT PK_SENSORES_OPERACAO PRIMARY KEY (ID_OPERACAO);

-- Adicionar PK em ALERTAS (se não existir)
ALTER TABLE ALERTAS 
ADD CONSTRAINT PK_ALERTAS PRIMARY KEY (ID_ALERTA);

-- Adicionar PK em RISCO_OPERACIONAL (se não existir)
ALTER TABLE RISCO_OPERACIONAL 
ADD CONSTRAINT PK_RISCO_OPERACIONAL PRIMARY KEY (ID_RISCO);

-- ─── 2. FOREIGN KEYS (Integridade Referencial) ──────────────────────────

-- Garantir que todo alerta pertence a uma operação existente
ALTER TABLE ALERTAS
ADD CONSTRAINT FK_ALERTAS_OPERACAO 
FOREIGN KEY (ID_OPERACAO) 
REFERENCES SENSORES_OPERACAO(ID_OPERACAO)
ON DELETE CASCADE;

-- ─── 3. CONSTRAINTS DE CHECAGEM (Validação de Domínio) ─────────────────

-- Validar faixas de valores em SENSORES_OPERACAO
ALTER TABLE SENSORES_OPERACAO
ADD CONSTRAINT CHK_CHUVA_72H 
CHECK (CHUVA_72H >= 0 AND CHUVA_72H <= 200);

ALTER TABLE SENSORES_OPERACAO
ADD CONSTRAINT CHK_UMIDADE_SOLO 
CHECK (UMIDADE_SOLO >= 0 AND UMIDADE_SOLO <= 100);

ALTER TABLE SENSORES_OPERACAO
ADD CONSTRAINT CHK_DECLIVIDADE 
CHECK (DECLIVIDADE >= 0 AND DECLIVIDADE <= 45);

ALTER TABLE SENSORES_OPERACAO
ADD CONSTRAINT CHK_DISTANCIA_AGUA 
CHECK (DISTANCIA_AGUA > 0);

ALTER TABLE SENSORES_OPERACAO
ADD CONSTRAINT CHK_TEMPERATURA 
CHECK (TEMPERATURA >= -10 AND TEMPERATURA <= 50);

ALTER TABLE SENSORES_OPERACAO
ADD CONSTRAINT CHK_PESO_EQUIPAMENTO 
CHECK (PESO_EQUIPAMENTO >= 3000 AND PESO_EQUIPAMENTO <= 20000);

ALTER TABLE SENSORES_OPERACAO
ADD CONSTRAINT CHK_HORA_OPERACAO 
CHECK (HORA_OPERACAO >= 6 AND HORA_OPERACAO <= 18);

ALTER TABLE SENSORES_OPERACAO
ADD CONSTRAINT CHK_HIST_ATOLAMENTOS 
CHECK (HIST_ATOLAMENTOS >= 0);

ALTER TABLE SENSORES_OPERACAO
ADD CONSTRAINT CHK_NIVEL_RISCO 
CHECK (NIVEL_RISCO IN ('BAIXO', 'MEDIO', 'ALTO'));

ALTER TABLE SENSORES_OPERACAO
ADD CONSTRAINT CHK_FONTE_DADOS 
CHECK (FONTE_DADOS IN ('MANUAL', 'IOT', 'API'));

-- Validar scores e probabilidades em ALERTAS
ALTER TABLE ALERTAS
ADD CONSTRAINT CHK_SCORE_RISCO 
CHECK (SCORE_RISCO >= 0 AND SCORE_RISCO <= 100);

ALTER TABLE ALERTAS
ADD CONSTRAINT CHK_PROB_BAIXO 
CHECK (PROB_BAIXO >= 0 AND PROB_BAIXO <= 100);

ALTER TABLE ALERTAS
ADD CONSTRAINT CHK_PROB_MEDIO 
CHECK (PROB_MEDIO >= 0 AND PROB_MEDIO <= 100);

ALTER TABLE ALERTAS
ADD CONSTRAINT CHK_PROB_ALTO 
CHECK (PROB_ALTO >= 0 AND PROB_ALTO <= 100);

ALTER TABLE ALERTAS
ADD CONSTRAINT CHK_NIVEL_RISCO_ALT 
CHECK (NIVEL_RISCO IN ('BAIXO', 'MEDIO', 'ALTO'));

-- ─── 4. ÍNDICES PARA PERFORMANCE ────────────────────────────────────────

-- Índice composto para consultas por período e nível de risco
CREATE INDEX IDX_SENSORES_DATA_NIVEL 
ON SENSORES_OPERACAO(DATA_COLETA, NIVEL_RISCO);

-- Índice para consultas por equipamento
CREATE INDEX IDX_SENSORES_EQUIPAMENTO 
ON SENSORES_OPERACAO(EQUIPAMENTO);

-- Índice para consultas por fonte de dados
CREATE INDEX IDX_SENSORES_FONTE 
ON SENSORES_OPERACAO(FONTE_DADOS);

-- Índice para consultas por operador
CREATE INDEX IDX_SENSORES_OPERADOR 
ON SENSORES_OPERACAO(OPERADOR_ID)
WHERE OPERADOR_ID IS NOT NULL;

-- Índice para consultas por gleba
CREATE INDEX IDX_SENSORES_GLEBA 
ON SENSORES_OPERACAO(GLEBA_ID)
WHERE GLEBA_ID IS NOT NULL;

-- Índice para consultas de alertas por data
CREATE INDEX IDX_ALERTAS_DATA 
ON ALERTAS(DATA_GERACAO);

-- Índice para consultas de alertas por nível de risco
CREATE INDEX IDX_ALERTAS_NIVEL 
ON ALERTAS(NIVEL_RISCO);

-- Índice para consultas de alertas por score (high-risk first)
CREATE INDEX IDX_ALERTAS_SCORE 
ON ALERTAS(SCORE_RISCO DESC);

-- ─── 5. VALORES DEFAULT ─────────────────────────────────────────────────

-- Default para DATA_COLETA
ALTER TABLE SENSORES_OPERACAO 
MODIFY DATA_COLETA DEFAULT SYSDATE;

-- Default para DATA_GERACAO em alertas
ALTER TABLE ALERTAS 
MODIFY DATA_GERACAO DEFAULT SYSDATE;

-- Default para FONTE_DADOS
ALTER TABLE SENSORES_OPERACAO 
MODIFY FONTE_DADOS DEFAULT 'MANUAL';

-- ─── 6. COMENTÁRIOS NAS TABELAS E COLUNAS ───────────────────────────────

-- Comentários na tabela SENSORES_OPERACAO
COMMENT ON TABLE SENSORES_OPERACAO IS 
'Armazena dados brutos de operações agrícolas capturados por sensores IoT, APIs climáticas ou entrada manual';

COMMENT ON COLUMN SENSORES_OPERACAO.ID_OPERACAO IS 
'Identificador único da operação (formato: YYYYMMDDHHMMSSMS)';

COMMENT ON COLUMN SENSORES_OPERACAO.CHUVA_72H IS 
'Volume de chuva acumulada nas últimas 72 horas em milímetros (0-200mm)';

COMMENT ON COLUMN SENSORES_OPERACAO.UMIDADE_SOLO IS 
'Percentual de umidade do solo medido por sensor IoT (0-100%)';

COMMENT ON COLUMN SENSORES_OPERACAO.DECLIVIDADE IS 
'Inclinação do terreno em graus (0-45°)';

COMMENT ON COLUMN SENSORES_OPERACAO.DISTANCIA_AGUA IS 
'Distância até o corpo d água mais próximo em metros';

COMMENT ON COLUMN SENSORES_OPERACAO.FONTE_DADOS IS 
'Origem dos dados: MANUAL (inserção manual), IOT (sensores físicos), API (APIs climáticas)';

-- Comentários na tabela ALERTAS
COMMENT ON TABLE ALERTAS IS 
'Armazena resultados das previsões do modelo de Machine Learning com scores e recomendações';

COMMENT ON COLUMN ALERTAS.SCORE_RISCO IS 
'Score de risco calculado pelo modelo (0-100, onde 100 = risco máximo)';

COMMENT ON COLUMN ALERTAS.PROB_BAIXO IS 
'Probabilidade de risco baixo em percentual (0-100%)';

COMMENT ON COLUMN ALERTAS.PROB_MEDIO IS 
'Probabilidade de risco médio em percentual (0-100%)';

COMMENT ON COLUMN ALERTAS.PROB_ALTO IS 
'Probabilidade de risco alto em percentual (0-100%)';

-- ─── 7. SEQUENCES PARA AUTO-INCREMENT (se necessário) ───────────────────

-- Se preferir usar sequences ao invés de timestamps para IDs
-- Descomente e adapte conforme necessário:

/*
CREATE SEQUENCE SEQ_OPERACAO
START WITH 1
INCREMENT BY 1
NOCACHE
NOCYCLE;

CREATE SEQUENCE SEQ_ALERTA
START WITH 1
INCREMENT BY 1
NOCACHE
NOCYCLE;
*/

-- ─── 8. AUDITORIA - Triggers para rastreamento ──────────────────────────

-- Adicionar colunas de auditoria (se ainda não existirem)
-- ALTER TABLE SENSORES_OPERACAO ADD CRIADO_EM TIMESTAMP DEFAULT SYSDATE;
-- ALTER TABLE SENSORES_OPERACAO ADD MODIFICADO_EM TIMESTAMP;
-- ALTER TABLE SENSORES_OPERACAO ADD CRIADO_POR VARCHAR2(100);

-- ─── 9. VERIFICAÇÃO FINAL ────────────────────────────────────────────────

-- Verificar constraints criadas
SELECT CONSTRAINT_NAME, CONSTRAINT_TYPE, TABLE_NAME
FROM USER_CONSTRAINTS
WHERE TABLE_NAME IN ('SENSORES_OPERACAO', 'ALERTAS', 'RISCO_OPERACIONAL')
ORDER BY TABLE_NAME, CONSTRAINT_TYPE;

-- Verificar índices criados
SELECT INDEX_NAME, TABLE_NAME, UNIQUENESS
FROM USER_INDEXES
WHERE TABLE_NAME IN ('SENSORES_OPERACAO', 'ALERTAS', 'RISCO_OPERACIONAL')
ORDER BY TABLE_NAME;

COMMIT;
```

---

### 2. Procedures Oracle

**Arquivo: `sql/02_procedures.sql`**

```sql
-- ========================================================================
-- AgroRisk AI - Procedures Armazenadas
-- Arquivo: sql/02_procedures.sql
-- Objetivo: Procedures para operações recorrentes e cálculos
-- ========================================================================

-- ─── 1. PROCEDURE: Inserir Operação Completa ────────────────────────────

CREATE OR REPLACE PROCEDURE SP_INSERIR_OPERACAO_COMPLETA (
    p_id_operacao         IN VARCHAR2,
    p_equipamento         IN VARCHAR2,
    p_chuva_72h           IN NUMBER,
    p_umidade_solo        IN NUMBER,
    p_declividade         IN NUMBER,
    p_distancia_agua      IN NUMBER,
    p_temperatura         IN NUMBER,
    p_tipo_solo           IN VARCHAR2,
    p_tipo_pneu           IN VARCHAR2,
    p_peso_equipamento    IN NUMBER,
    p_hora_operacao       IN NUMBER,
    p_hist_atolamentos    IN NUMBER,
    p_fonte_dados         IN VARCHAR2,
    p_nivel_risco         IN VARCHAR2,
    p_operador_id         IN VARCHAR2 DEFAULT NULL,
    p_gleba_id            IN VARCHAR2 DEFAULT NULL,
    p_score_risco         IN NUMBER,
    p_prob_baixo          IN NUMBER,
    p_prob_medio          IN NUMBER,
    p_prob_alto           IN NUMBER,
    p_recomendacao        IN VARCHAR2,
    p_resultado           OUT VARCHAR2
)
AS
    v_id_alerta VARCHAR2(50);
BEGIN
    -- 1. Inserir em SENSORES_OPERACAO
    INSERT INTO SENSORES_OPERACAO (
        ID_OPERACAO, EQUIPAMENTO, CHUVA_72H, UMIDADE_SOLO, DECLIVIDADE,
        DISTANCIA_AGUA, TEMPERATURA, TIPO_SOLO, TIPO_PNEU, PESO_EQUIPAMENTO,
        HORA_OPERACAO, HIST_ATOLAMENTOS, FONTE_DADOS, DATA_COLETA, 
        NIVEL_RISCO, OPERADOR_ID, GLEBA_ID
    ) VALUES (
        p_id_operacao, p_equipamento, p_chuva_72h, p_umidade_solo, p_declividade,
        p_distancia_agua, p_temperatura, p_tipo_solo, p_tipo_pneu, p_peso_equipamento,
        p_hora_operacao, p_hist_atolamentos, p_fonte_dados, SYSDATE,
        p_nivel_risco, p_operador_id, p_gleba_id
    );
    
    -- 2. Gerar ID do alerta
    v_id_alerta := 'ALT-' || p_id_operacao;
    
    -- 3. Inserir em ALERTAS
    INSERT INTO ALERTAS (
        ID_ALERTA, ID_OPERACAO, SCORE_RISCO, PROB_BAIXO, PROB_MEDIO, 
        PROB_ALTO, NIVEL_RISCO, RECOMENDACAO, DATA_GERACAO
    ) VALUES (
        v_id_alerta, p_id_operacao, p_score_risco, p_prob_baixo, p_prob_medio,
        p_prob_alto, p_nivel_risco, p_recomendacao, SYSDATE
    );
    
    COMMIT;
    p_resultado := 'SUCCESS: Operação ' || p_id_operacao || ' inserida com sucesso';
    
EXCEPTION
    WHEN DUP_VAL_ON_INDEX THEN
        ROLLBACK;
        p_resultado := 'ERROR: ID de operação já existe';
    WHEN OTHERS THEN
        ROLLBACK;
        p_resultado := 'ERROR: ' || SQLERRM;
END;
/

-- ─── 2. PROCEDURE: Atualizar Tabela de Risco Operacional ────────────────

CREATE OR REPLACE PROCEDURE SP_ATUALIZAR_RISCO_OPERACIONAL
AS
    v_count NUMBER;
BEGIN
    -- Limpar tabela antes de recalcular
    DELETE FROM RISCO_OPERACIONAL;
    
    -- Inserir dados agregados por equipamento
    INSERT INTO RISCO_OPERACIONAL (
        ID_RISCO, EQUIPAMENTO, TOTAL_OPERACOES, OPERACOES_ALTO_RISCO,
        OPERACOES_MEDIO_RISCO, OPERACOES_BAIXO_RISCO, SCORE_MEDIO,
        UMIDADE_MEDIA, CHUVA_MEDIA, PERIODO_INICIO, PERIODO_FIM
    )
    SELECT
        'RISK-' || EQUIPAMENTO || '-' || TO_CHAR(SYSDATE, 'YYYYMMDD') AS ID_RISCO,
        EQUIPAMENTO,
        COUNT(*) AS TOTAL_OPERACOES,
        SUM(CASE WHEN NIVEL_RISCO = 'ALTO' THEN 1 ELSE 0 END) AS OPERACOES_ALTO_RISCO,
        SUM(CASE WHEN NIVEL_RISCO = 'MEDIO' THEN 1 ELSE 0 END) AS OPERACOES_MEDIO_RISCO,
        SUM(CASE WHEN NIVEL_RISCO = 'BAIXO' THEN 1 ELSE 0 END) AS OPERACOES_BAIXO_RISCO,
        ROUND(AVG(a.SCORE_RISCO), 2) AS SCORE_MEDIO,
        ROUND(AVG(s.UMIDADE_SOLO), 2) AS UMIDADE_MEDIA,
        ROUND(AVG(s.CHUVA_72H), 2) AS CHUVA_MEDIA,
        MIN(s.DATA_COLETA) AS PERIODO_INICIO,
        MAX(s.DATA_COLETA) AS PERIODO_FIM
    FROM SENSORES_OPERACAO s
    JOIN ALERTAS a ON s.ID_OPERACAO = a.ID_OPERACAO
    GROUP BY EQUIPAMENTO;
    
    v_count := SQL%ROWCOUNT;
    COMMIT;
    
    DBMS_OUTPUT.PUT_LINE('Tabela RISCO_OPERACIONAL atualizada com ' || v_count || ' registros');
    
EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        DBMS_OUTPUT.PUT_LINE('Erro ao atualizar RISCO_OPERACIONAL: ' || SQLERRM);
        RAISE;
END;
/

-- ─── 3. PROCEDURE: Limpeza de Dados Antigos (Data Retention) ────────────

CREATE OR REPLACE PROCEDURE SP_LIMPAR_DADOS_ANTIGOS (
    p_dias_retencao IN NUMBER DEFAULT 365,
    p_resultado OUT VARCHAR2
)
AS
    v_data_limite DATE;
    v_count_sensores NUMBER;
    v_count_alertas NUMBER;
BEGIN
    v_data_limite := SYSDATE - p_dias_retencao;
    
    -- Deletar alertas antigos primeiro (FK cascade deve cuidar disso, mas é mais seguro)
    DELETE FROM ALERTAS
    WHERE DATA_GERACAO < v_data_limite;
    v_count_alertas := SQL%ROWCOUNT;
    
    -- Deletar operações antigas
    DELETE FROM SENSORES_OPERACAO
    WHERE DATA_COLETA < v_data_limite;
    v_count_sensores := SQL%ROWCOUNT;
    
    COMMIT;
    
    p_resultado := 
        'Limpeza concluída: ' || 
        v_count_sensores || ' operações e ' || 
        v_count_alertas || ' alertas removidos (> ' || 
        p_dias_retencao || ' dias)';
    
EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        p_resultado := 'ERROR: ' || SQLERRM;
END;
/

-- ─── 4. PROCEDURE: Validar Integridade dos Dados ─────────────────────────

CREATE OR REPLACE PROCEDURE SP_VALIDAR_INTEGRIDADE (
    p_resultado OUT VARCHAR2
)
AS
    v_operacoes_sem_alerta NUMBER;
    v_alertas_orfaos NUMBER;
    v_valores_invalidos NUMBER;
    v_status VARCHAR2(2000);
BEGIN
    -- 1. Verificar operações sem alertas
    SELECT COUNT(*)
    INTO v_operacoes_sem_alerta
    FROM SENSORES_OPERACAO s
    WHERE NOT EXISTS (
        SELECT 1 FROM ALERTAS a WHERE a.ID_OPERACAO = s.ID_OPERACAO
    );
    
    -- 2. Verificar alertas órfãos (não deveria existir com FK)
    SELECT COUNT(*)
    INTO v_alertas_orfaos
    FROM ALERTAS a
    WHERE NOT EXISTS (
        SELECT 1 FROM SENSORES_OPERACAO s WHERE s.ID_OPERACAO = a.ID_OPERACAO
    );
    
    -- 3. Verificar valores fora da faixa esperada (apesar das constraints)
    SELECT COUNT(*)
    INTO v_valores_invalidos
    FROM SENSORES_OPERACAO
    WHERE UMIDADE_SOLO < 0 OR UMIDADE_SOLO > 100
       OR CHUVA_72H < 0
       OR DECLIVIDADE < 0 OR DECLIVIDADE > 45;
    
    -- Montar resultado
    v_status := 
        'Operações sem alerta: ' || v_operacoes_sem_alerta || CHR(10) ||
        'Alertas órfãos: ' || v_alertas_orfaos || CHR(10) ||
        'Valores inválidos: ' || v_valores_invalidos;
    
    IF v_operacoes_sem_alerta = 0 AND v_alertas_orfaos = 0 AND v_valores_invalidos = 0 THEN
        p_resultado := 'OK: ' || v_status;
    ELSE
        p_resultado := 'WARNINGS: ' || v_status;
    END IF;
    
EXCEPTION
    WHEN OTHERS THEN
        p_resultado := 'ERROR: ' || SQLERRM;
END;
/

-- ─── 5. PROCEDURE: Gerar Relatório de Desempenho por Período ─────────────

CREATE OR REPLACE PROCEDURE SP_RELATORIO_PERIODO (
    p_data_inicio IN DATE,
    p_data_fim IN DATE
)
AS
    CURSOR c_relatorio IS
        SELECT 
            s.NIVEL_RISCO,
            COUNT(*) AS TOTAL,
            ROUND(AVG(a.SCORE_RISCO), 2) AS SCORE_MEDIO,
            ROUND(AVG(s.UMIDADE_SOLO), 2) AS UMIDADE_MEDIA,
            MIN(a.SCORE_RISCO) AS SCORE_MINIMO,
            MAX(a.SCORE_RISCO) AS SCORE_MAXIMO
        FROM SENSORES_OPERACAO s
        JOIN ALERTAS a ON s.ID_OPERACAO = a.ID_OPERACAO
        WHERE s.DATA_COLETA BETWEEN p_data_inicio AND p_data_fim
        GROUP BY s.NIVEL_RISCO
        ORDER BY 
            CASE s.NIVEL_RISCO 
                WHEN 'ALTO' THEN 1 
                WHEN 'MEDIO' THEN 2 
                WHEN 'BAIXO' THEN 3 
            END;
BEGIN
    DBMS_OUTPUT.PUT_LINE('========================================');
    DBMS_OUTPUT.PUT_LINE('RELATÓRIO DE RISCO - PERÍODO');
    DBMS_OUTPUT.PUT_LINE('De: ' || TO_CHAR(p_data_inicio, 'DD/MM/YYYY'));
    DBMS_OUTPUT.PUT_LINE('Até: ' || TO_CHAR(p_data_fim, 'DD/MM/YYYY'));
    DBMS_OUTPUT.PUT_LINE('========================================');
    DBMS_OUTPUT.PUT_LINE('');
    
    FOR rec IN c_relatorio LOOP
        DBMS_OUTPUT.PUT_LINE('Nível: ' || rec.NIVEL_RISCO);
        DBMS_OUTPUT.PUT_LINE('  Total de operações: ' || rec.TOTAL);
        DBMS_OUTPUT.PUT_LINE('  Score médio: ' || rec.SCORE_MEDIO);
        DBMS_OUTPUT.PUT_LINE('  Umidade média: ' || rec.UMIDADE_MEDIA || '%');
        DBMS_OUTPUT.PUT_LINE('  Score mínimo: ' || rec.SCORE_MINIMO);
        DBMS_OUTPUT.PUT_LINE('  Score máximo: ' || rec.SCORE_MAXIMO);
        DBMS_OUTPUT.PUT_LINE('');
    END LOOP;
    
EXCEPTION
    WHEN OTHERS THEN
        DBMS_OUTPUT.PUT_LINE('Erro ao gerar relatório: ' || SQLERRM);
END;
/
```

---

### 3. Funções Oracle

**Arquivo: `sql/03_funcoes.sql`**

```sql
-- ========================================================================
-- AgroRisk AI - Funções Armazenadas
-- Arquivo: sql/03_funcoes.sql
-- Objetivo: Funções para cálculos e consultas reutilizáveis
-- ========================================================================

-- ─── 1. FUNÇÃO: Calcular Score Médio por Equipamento ────────────────────

CREATE OR REPLACE FUNCTION FN_SCORE_MEDIO_EQUIPAMENTO (
    p_equipamento IN VARCHAR2,
    p_dias IN NUMBER DEFAULT 30
)
RETURN NUMBER
AS
    v_score_medio NUMBER;
BEGIN
    SELECT ROUND(AVG(a.SCORE_RISCO), 2)
    INTO v_score_medio
    FROM SENSORES_OPERACAO s
    JOIN ALERTAS a ON s.ID_OPERACAO = a.ID_OPERACAO
    WHERE s.EQUIPAMENTO = p_equipamento
      AND s.DATA_COLETA >= SYSDATE - p_dias;
    
    RETURN NVL(v_score_medio, 0);
    
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RETURN 0;
    WHEN OTHERS THEN
        RETURN -1;
END;
/

-- ─── 2. FUNÇÃO: Contar Operações de Alto Risco ──────────────────────────

CREATE OR REPLACE FUNCTION FN_CONTAR_ALTO_RISCO (
    p_data_inicio IN DATE DEFAULT SYSDATE - 7,
    p_data_fim IN DATE DEFAULT SYSDATE
)
RETURN NUMBER
AS
    v_count NUMBER;
BEGIN
    SELECT COUNT(*)
    INTO v_count
    FROM SENSORES_OPERACAO
    WHERE NIVEL_RISCO = 'ALTO'
      AND DATA_COLETA BETWEEN p_data_inicio AND p_data_fim;
    
    RETURN v_count;
    
EXCEPTION
    WHEN OTHERS THEN
        RETURN -1;
END;
/

-- ─── 3. FUNÇÃO: Classificar Risco de uma Gleba ──────────────────────────

CREATE OR REPLACE FUNCTION FN_CLASSIFICAR_RISCO_GLEBA (
    p_gleba_id IN VARCHAR2
)
RETURN VARCHAR2
AS
    v_score_medio NUMBER;
    v_classificacao VARCHAR2(10);
BEGIN
    -- Calcular score médio das operações na gleba
    SELECT ROUND(AVG(a.SCORE_RISCO), 2)
    INTO v_score_medio
    FROM SENSORES_OPERACAO s
    JOIN ALERTAS a ON s.ID_OPERACAO = a.ID_OPERACAO
    WHERE s.GLEBA_ID = p_gleba_id;
    
    -- Classificar baseado no score médio
    IF v_score_medio >= 70 THEN
        v_classificacao := 'ALTO';
    ELSIF v_score_medio >= 30 THEN
        v_classificacao := 'MEDIO';
    ELSE
        v_classificacao := 'BAIXO';
    END IF;
    
    RETURN v_classificacao;
    
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RETURN 'SEM DADOS';
    WHEN OTHERS THEN
        RETURN 'ERRO';
END;
/

-- ─── 4. FUNÇÃO: Calcular Taxa de Risco Alto (%) ─────────────────────────

CREATE OR REPLACE FUNCTION FN_TAXA_RISCO_ALTO (
    p_equipamento IN VARCHAR2 DEFAULT NULL,
    p_dias IN NUMBER DEFAULT 30
)
RETURN NUMBER
AS
    v_total NUMBER;
    v_alto NUMBER;
    v_taxa NUMBER;
BEGIN
    IF p_equipamento IS NULL THEN
        -- Taxa geral
        SELECT COUNT(*), SUM(CASE WHEN NIVEL_RISCO = 'ALTO' THEN 1 ELSE 0 END)
        INTO v_total, v_alto
        FROM SENSORES_OPERACAO
        WHERE DATA_COLETA >= SYSDATE - p_dias;
    ELSE
        -- Taxa por equipamento
        SELECT COUNT(*), SUM(CASE WHEN NIVEL_RISCO = 'ALTO' THEN 1 ELSE 0 END)
        INTO v_total, v_alto
        FROM SENSORES_OPERACAO
        WHERE EQUIPAMENTO = p_equipamento
          AND DATA_COLETA >= SYSDATE - p_dias;
    END IF;
    
    IF v_total = 0 THEN
        RETURN 0;
    END IF;
    
    v_taxa := ROUND((v_alto / v_total) * 100, 2);
    RETURN v_taxa;
    
EXCEPTION
    WHEN OTHERS THEN
        RETURN -1;
END;
/

-- ─── 5. FUNÇÃO: Obter Última Operação de um Operador ────────────────────

CREATE OR REPLACE FUNCTION FN_ULTIMA_OPERACAO_OPERADOR (
    p_operador_id IN VARCHAR2
)
RETURN VARCHAR2
AS
    v_id_operacao VARCHAR2(50);
BEGIN
    SELECT ID_OPERACAO
    INTO v_id_operacao
    FROM (
        SELECT ID_OPERACAO
        FROM SENSORES_OPERACAO
        WHERE OPERADOR_ID = p_operador_id
        ORDER BY DATA_COLETA DESC
    )
    WHERE ROWNUM = 1;
    
    RETURN v_id_operacao;
    
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RETURN NULL;
    WHEN OTHERS THEN
        RETURN 'ERRO';
END;
/

-- ─── 6. FUNÇÃO: Validar se Operação pode Prosseguir ─────────────────────

CREATE OR REPLACE FUNCTION FN_VALIDAR_OPERACAO (
    p_umidade_solo IN NUMBER,
    p_chuva_72h IN NUMBER,
    p_distancia_agua IN NUMBER
)
RETURN VARCHAR2
AS
    v_resultado VARCHAR2(200);
BEGIN
    -- Regras de negócio para validação
    IF p_umidade_solo > 80 OR p_chuva_72h > 90 THEN
        v_resultado := 'BLOQUEADO: Condições climáticas críticas';
    ELSIF p_distancia_agua < 50 THEN
        v_resultado := 'BLOQUEADO: Proximidade crítica de corpo d água';
    ELSIF p_umidade_solo > 65 AND p_distancia_agua < 100 THEN
        v_resultado := 'ATENÇÃO: Prossiga com extrema cautela';
    ELSE
        v_resultado := 'LIBERADO: Condições dentro dos parâmetros';
    END IF;
    
    RETURN v_resultado;
END;
/
```

---

**(Continuando no próximo arquivo devido ao limite de caracteres...)**

### 4. Views Analíticas

**Arquivo: `sql/04_views_analiticas.sql`**

```sql
-- ========================================================================
-- AgroRisk AI - Views Analíticas
-- Arquivo: sql/04_views_analiticas.sql
-- Objetivo: Views para análises e dashboards
-- ========================================================================

-- ─── 1. VIEW: Operações Completas (JOIN Sensores + Alertas) ─────────────

CREATE OR REPLACE VIEW VW_OPERACOES_COMPLETAS AS
SELECT 
    s.ID_OPERACAO,
    s.EQUIPAMENTO,
    s.CHUVA_72H,
    s.UMIDADE_SOLO,
    s.DECLIVIDADE,
    s.DISTANCIA_AGUA,
    s.TEMPERATURA,
    s.TIPO_SOLO,
    s.TIPO_PNEU,
    s.PESO_EQUIPAMENTO,
    s.HORA_OPERACAO,
    s.HIST_ATOLAMENTOS,
    s.FONTE_DADOS,
    s.DATA_COLETA,
    s.NIVEL_RISCO,
    s.OPERADOR_ID,
    s.GLEBA_ID,
    a.ID_ALERTA,
    a.SCORE_RISCO,
    a.PROB_BAIXO,
    a.PROB_MEDIO,
    a.PROB_ALTO,
    a.RECOMENDACAO,
    a.DATA_GERACAO
FROM SENSORES_OPERACAO s
JOIN ALERTAS a ON s.ID_OPERACAO = a.ID_OPERACAO;

-- ─── 2. VIEW: Dashboard Executivo (Últimas 24h) ─────────────────────────

CREATE OR REPLACE VIEW VW_DASHBOARD_24H AS
SELECT 
    NIVEL_RISCO,
    COUNT(*) AS TOTAL_OPERACOES,
    ROUND(AVG(SCORE_RISCO), 2) AS SCORE_MEDIO,
    ROUND(AVG(UMIDADE_SOLO), 2) AS UMIDADE_MEDIA,
    ROUND(AVG(CHUVA_72H), 2) AS CHUVA_MEDIA,
    MIN(SCORE_RISCO) AS SCORE_MINIMO,
    MAX(SCORE_RISCO) AS SCORE_MAXIMO
FROM VW_OPERACOES_COMPLETAS
WHERE DATA_COLETA >= SYSDATE - 1
GROUP BY NIVEL_RISCO
ORDER BY 
    CASE NIVEL_RISCO 
        WHEN 'ALTO' THEN 1 
        WHEN 'MEDIO' THEN 2 
        WHEN 'BAIXO' THEN 3 
    END;

-- ─── 3. VIEW: Ranking de Equipamentos por Risco ─────────────────────────

CREATE OR REPLACE VIEW VW_RANKING_EQUIPAMENTOS AS
SELECT 
    EQUIPAMENTO,
    COUNT(*) AS TOTAL_OPERACOES,
    SUM(CASE WHEN NIVEL_RISCO = 'ALTO' THEN 1 ELSE 0 END) AS OPS_ALTO_RISCO,
    ROUND(AVG(SCORE_RISCO), 2) AS SCORE_MEDIO,
    ROUND((SUM(CASE WHEN NIVEL_RISCO = 'ALTO' THEN 1 ELSE 0 END) / COUNT(*)) * 100, 2) AS TAXA_RISCO_ALTO_PCT
FROM VW_OPERACOES_COMPLETAS
WHERE DATA_COLETA >= SYSDATE - 30
GROUP BY EQUIPAMENTO
ORDER BY SCORE_MEDIO DESC;

-- ─── 4. VIEW: Alertas Críticos (Últimas 48h) ────────────────────────────

CREATE OR REPLACE VIEW VW_ALERTAS_CRITICOS AS
SELECT 
    ID_ALERTA,
    ID_OPERACAO,
    EQUIPAMENTO,
    SCORE_RISCO,
    NIVEL_RISCO,
    UMIDADE_SOLO,
    CHUVA_72H,
    DISTANCIA_AGUA,
    RECOMENDACAO,
    DATA_GERACAO,
    OPERADOR_ID,
    GLEBA_ID
FROM VW_OPERACOES_COMPLETAS
WHERE NIVEL_RISCO = 'ALTO'
  AND DATA_GERACAO >= SYSDATE - 2
ORDER BY SCORE_RISCO DESC, DATA_GERACAO DESC;

-- ─── 5. VIEW: Histórico por Gleba ───────────────────────────────────────

CREATE OR REPLACE VIEW VW_HISTORICO_GLEBA AS
SELECT 
    GLEBA_ID,
    COUNT(*) AS TOTAL_OPERACOES,
    ROUND(AVG(SCORE_RISCO), 2) AS SCORE_MEDIO,
    MAX(SCORE_RISCO) AS SCORE_MAXIMO,
    SUM(CASE WHEN NIVEL_RISCO = 'ALTO' THEN 1 ELSE 0 END) AS OPERACOES_ALTO_RISCO,
    ROUND(AVG(UMIDADE_SOLO), 2) AS UMIDADE_MEDIA,
    ROUND(AVG(DECLIVIDADE), 2) AS DECLIVIDADE_MEDIA,
    MIN(DATA_COLETA) AS PRIMEIRA_OPERACAO,
    MAX(DATA_COLETA) AS ULTIMA_OPERACAO
FROM VW_OPERACOES_COMPLETAS
WHERE GLEBA_ID IS NOT NULL
GROUP BY GLEBA_ID
ORDER BY SCORE_MEDIO DESC;
```

---

## Checklist de Entregas

- [ ] `sql/01_otimizacao_schema.sql` - Constraints e índices
- [ ] `sql/02_procedures.sql` - Procedures principais
- [ ] `sql/03_funcoes.sql` - Funções reutilizáveis
- [ ] `sql/04_views_analiticas.sql` - Views para dashboards
- [ ] `sql/05_queries_dashboard.sql` - Queries prontas
- [ ] `sql/06_manutencao.sql` - Scripts de manutenção
- [ ] `data/pipeline/etl_validacao.py` - Pipeline Python de validação
- [ ] `data/pipeline/etl_agregacao.py` - Pipeline de agregação
- [ ] `docs/dicionario_dados.md` - Documentação completa
- [ ] README específico da camada de dados

---

## Critérios de Avaliação

1. **Qualidade do Schema** (30%): Constraints, índices, normalização
2. **Procedures e Funções** (25%): Reutilização, tratamento de erros
3. **Performance** (20%): Índices adequados, queries otimizadas
4. **Pipeline ETL** (15%): Validação e integridade dos dados
5. **Documentação** (10%): Dicionário de dados completo

---

Boa sorte! 🚀
