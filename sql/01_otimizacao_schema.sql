-- =========================================================
-- AGORISK - SPRINT 3
-- ENGENHARIA DE DADOS
-- 01 - OTIMIZACAO DO SCHEMA
-- =========================================================


-- =========================================================
-- 1. VALIDACAO DOS DADOS DE SENSORES
-- =========================================================

ALTER TABLE sensores_operacao
ADD CONSTRAINT ck_sensores_chuva
CHECK (chuva_72h >= 0);

ALTER TABLE sensores_operacao
ADD CONSTRAINT ck_sensores_umidade
CHECK (umidade_solo >= 0 AND umidade_solo <= 100);

ALTER TABLE sensores_operacao
ADD CONSTRAINT ck_sensores_declividade
CHECK (declividade >= 0);

ALTER TABLE sensores_operacao
ADD CONSTRAINT ck_sensores_distancia
CHECK (distancia_agua >= 0);

ALTER TABLE sensores_operacao
ADD CONSTRAINT ck_sensores_temperatura
CHECK (temperatura >= -50 AND temperatura <= 60);

ALTER TABLE sensores_operacao
ADD CONSTRAINT ck_sensores_risco
CHECK (nivel_risco IN ('BAIXO', 'MEDIO', 'ALTO'));


-- =========================================================
-- 2. VALIDACAO DOS SCORES DE RISCO
-- =========================================================

ALTER TABLE risco_operacional
ADD CONSTRAINT ck_risco_score
CHECK (score_risco >= 0 AND score_risco <= 100);

ALTER TABLE risco_operacional
ADD CONSTRAINT ck_risco_classificacao
CHECK (classificacao IN ('BAIXO', 'MEDIO', 'ALTO'));


-- =========================================================
-- 3. VALIDACAO DOS ALERTAS
-- =========================================================

ALTER TABLE alertas
ADD CONSTRAINT ck_alerta_nivel
CHECK (nivel_alerta IN ('BAIXO', 'MODERADO', 'CRITICO'));


-- =========================================================
-- 4. INTEGRIDADE HISTORICA
-- =========================================================

-- Adiciona o identificador da operacao nas tabelas de resultado
ALTER TABLE risco_operacional
ADD id_operacao NUMBER;

ALTER TABLE alertas
ADD id_operacao NUMBER;


-- =========================================================
-- 5. FOREIGN KEYS
-- =========================================================

-- Relaciona o score de risco com a operacao que o originou
ALTER TABLE risco_operacional
ADD CONSTRAINT fk_risco_operacao
FOREIGN KEY (id_operacao)
REFERENCES sensores_operacao(id);

-- Relaciona o alerta com a operacao que o originou
ALTER TABLE alertas
ADD CONSTRAINT fk_alerta_operacao
FOREIGN KEY (id_operacao)
REFERENCES sensores_operacao(id);


-- =========================================================
-- 6. INDICES PARA CONSULTAS FREQUENTES
-- =========================================================

CREATE INDEX idx_sensores_equipamento
ON sensores_operacao (equipamento);

CREATE INDEX idx_sensores_data
ON sensores_operacao (data_coleta);

CREATE INDEX idx_risco_equipamento
ON risco_operacional (equipamento);

CREATE INDEX idx_risco_score
ON risco_operacional (score_risco);

CREATE INDEX idx_risco_classificacao
ON risco_operacional (classificacao);

CREATE INDEX idx_risco_id_operacao
ON risco_operacional (id_operacao);

CREATE INDEX idx_alertas_equipamento
ON alertas (equipamento);

CREATE INDEX idx_alertas_nivel
ON alertas (nivel_alerta);

CREATE INDEX idx_alertas_data
ON alertas (data_alerta);

CREATE INDEX idx_alerta_id_operacao
ON alertas (id_operacao);


-- =========================================================
-- 7. VERIFICACAO DAS CONSTRAINTS
-- =========================================================

SELECT
    constraint_name,
    table_name,
    constraint_type,
    status
FROM user_constraints
WHERE table_name IN (
    'SENSORES_OPERACAO',
    'RISCO_OPERACIONAL',
    'ALERTAS'
)
ORDER BY table_name, constraint_name;


-- =========================================================
-- 8. VERIFICACAO DOS INDICES
-- =========================================================

SELECT
    index_name,
    table_name,
    uniqueness,
    status
FROM user_indexes
WHERE table_name IN (
    'SENSORES_OPERACAO',
    'RISCO_OPERACIONAL',
    'ALERTAS'
)

ORDER BY table_name, index_name;
