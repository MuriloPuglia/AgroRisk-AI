-- =========================================================
-- AGRORISK - SPRINT 3
-- ENGENHARIA DE DADOS
-- 06 - MANUTENCAO E INTEGRIDADE
-- =========================================================


-- =========================================================
-- 1. QUANTIDADE DE REGISTROS
-- =========================================================

SELECT
    'SENSORES_OPERACAO' AS tabela,
    COUNT(*) AS total
FROM sensores_operacao

UNION ALL

SELECT
    'RISCO_OPERACIONAL',
    COUNT(*)
FROM risco_operacional

UNION ALL

SELECT
    'ALERTAS',
    COUNT(*)
FROM alertas;


-- =========================================================
-- 2. VERIFICAR DADOS INVALIDOS DOS SENSORES
-- =========================================================

SELECT COUNT(*) AS sensores_invalidos
FROM sensores_operacao
WHERE chuva_72h < 0
   OR umidade_solo < 0
   OR umidade_solo > 100
   OR declividade < 0
   OR distancia_agua < 0
   OR temperatura < -50
   OR temperatura > 60
   OR (
        nivel_risco IS NOT NULL
        AND nivel_risco NOT IN (
            'BAIXO',
            'MEDIO',
            'ALTO'
        )
   );


-- =========================================================
-- 3. VERIFICAR SCORES INVALIDOS
-- =========================================================

SELECT COUNT(*) AS riscos_invalidos
FROM risco_operacional
WHERE score_risco < 0
   OR score_risco > 100
   OR classificacao NOT IN (
        'BAIXO',
        'MEDIO',
        'ALTO'
   );


-- =========================================================
-- 4. VERIFICAR ALERTAS INVALIDOS
-- =========================================================

SELECT COUNT(*) AS alertas_invalidos
FROM alertas
WHERE nivel_alerta NOT IN (
    'BAIXO',
    'MODERADO',
    'CRITICO'
);


-- =========================================================
-- 5. VERIFICAR REGISTROS LEGADOS
-- =========================================================

-- Scores criados antes da implementacao de ID_OPERACAO
SELECT COUNT(*) AS riscos_legados
FROM risco_operacional
WHERE id_operacao IS NULL;


-- Alertas criados antes da implementacao de ID_OPERACAO
SELECT COUNT(*) AS alertas_legados
FROM alertas
WHERE id_operacao IS NULL;


-- =========================================================
-- 6. VERIFICAR RISCOS ORFAOS
-- =========================================================

SELECT
    r.id,
    r.id_operacao,
    r.equipamento,
    r.score_risco,
    r.classificacao
FROM risco_operacional r
WHERE r.id_operacao IS NOT NULL
  AND NOT EXISTS (
      SELECT 1
      FROM sensores_operacao s
      WHERE s.id = r.id_operacao
  );


-- =========================================================
-- 7. VERIFICAR ALERTAS ORFAOS
-- =========================================================

SELECT
    a.id,
    a.id_operacao,
    a.equipamento,
    a.nivel_alerta,
    a.mensagem
FROM alertas a
WHERE a.id_operacao IS NOT NULL
  AND NOT EXISTS (
      SELECT 1
      FROM sensores_operacao s
      WHERE s.id = a.id_operacao
  );


-- =========================================================
-- 8. VERIFICAR DATAS NULAS
-- =========================================================

SELECT
    (
        SELECT COUNT(*)
        FROM sensores_operacao
        WHERE data_coleta IS NULL
    ) AS sensores_data_nula,

    (
        SELECT COUNT(*)
        FROM risco_operacional
        WHERE data_analise IS NULL
    ) AS riscos_data_nula,

    (
        SELECT COUNT(*)
        FROM alertas
        WHERE data_alerta IS NULL
    ) AS alertas_data_nula
FROM dual;


-- =========================================================
-- 9. VERIFICAR CONSTRAINTS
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
-- 10. VERIFICAR FOREIGN KEYS
-- =========================================================

SELECT
    constraint_name,
    table_name,
    constraint_type,
    status
FROM user_constraints
WHERE constraint_name IN (
    'FK_RISCO_OPERACAO',
    'FK_ALERTA_OPERACAO'
)
ORDER BY constraint_name;


-- =========================================================
-- 11. VERIFICAR INDICES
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


-- =========================================================
-- 12. VERIFICAR VIEWS DA SPRINT 3
-- =========================================================

SELECT
    view_name
FROM user_views
WHERE view_name LIKE 'VW_%'
ORDER BY view_name;


-- =========================================================
-- 13. VERIFICAR PROCEDURES E FUNCOES
-- =========================================================

SELECT
    object_name,
    object_type,
    status
FROM user_objects
WHERE object_name LIKE 'SP_%'
   OR object_name LIKE 'FN_%'
ORDER BY object_type, object_name;


-- =========================================================
-- 14. VERIFICAR OBJETOS INVALIDOS
-- =========================================================

SELECT
    object_name,
    object_type,
    status
FROM user_objects
WHERE status = 'INVALID'
  AND object_type IN (
      'PROCEDURE',
      'FUNCTION',
      'VIEW'
  )
ORDER BY object_type, object_name;


-- =========================================================
-- 15. ATUALIZAR ESTATISTICAS DAS TABELAS
-- =========================================================

BEGIN

    DBMS_STATS.GATHER_TABLE_STATS(
        ownname => USER,
        tabname => 'SENSORES_OPERACAO'
    );

    DBMS_STATS.GATHER_TABLE_STATS(
        ownname => USER,
        tabname => 'RISCO_OPERACIONAL'
    );

    DBMS_STATS.GATHER_TABLE_STATS(
        ownname => USER,
        tabname => 'ALERTAS'
    );

END;
/
