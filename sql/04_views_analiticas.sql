-- ============================================================
-- 04_views_analiticas.sql
-- AgroRisk-AI - Sprint 4
-- Views analíticas para dashboard e análise de risco
-- ============================================================


-- ============================================================
-- 1. RISCO POR EQUIPAMENTO
-- ============================================================

CREATE OR REPLACE VIEW VW_RISCO_POR_EQUIPAMENTO AS

SELECT
    s.EQUIPAMENTO,

    COUNT(*) AS TOTAL_OPERACOES,

    ROUND(
        SUM(
            CASE
                WHEN a.NIVEL_RISCO = 'ALTO'
                THEN 1
                ELSE 0
            END
        ) * 100 / COUNT(*),
        2
    ) AS PCT_ALTO,

    ROUND(
        SUM(
            CASE
                WHEN a.NIVEL_RISCO = 'MEDIO'
                THEN 1
                ELSE 0
            END
        ) * 100 / COUNT(*),
        2
    ) AS PCT_MEDIO,

    ROUND(
        SUM(
            CASE
                WHEN a.NIVEL_RISCO = 'BAIXO'
                THEN 1
                ELSE 0
            END
        ) * 100 / COUNT(*),
        2
    ) AS PCT_BAIXO,

    ROUND(
        AVG(a.SCORE_RISCO),
        2
    ) AS SCORE_MEDIO

FROM SENSORES_OPERACAO s

LEFT JOIN (

    SELECT
        ID_OPERACAO,
        NIVEL_RISCO,
        SCORE_RISCO,
        DATA_ALERTA,

        ROW_NUMBER() OVER (
            PARTITION BY ID_OPERACAO
            ORDER BY DATA_ALERTA DESC
        ) AS RN

    FROM ALERTAS

) a
    ON a.ID_OPERACAO = s.ID
   AND a.RN = 1

GROUP BY
    s.EQUIPAMENTO;


-- ============================================================
-- 2. RISCO POR REGIÃO
-- ============================================================

CREATE OR REPLACE VIEW VW_RISCO_POR_REGIAO AS

SELECT
    s.REGIAO,

    COUNT(*) AS TOTAL_OPERACOES,

    ROUND(
        SUM(
            CASE
                WHEN a.NIVEL_RISCO = 'ALTO'
                THEN 1
                ELSE 0
            END
        ) * 100 / COUNT(*),
        2
    ) AS PCT_ALTO,

    ROUND(
        SUM(
            CASE
                WHEN a.NIVEL_RISCO = 'MEDIO'
                THEN 1
                ELSE 0
            END
        ) * 100 / COUNT(*),
        2
    ) AS PCT_MEDIO,

    ROUND(
        SUM(
            CASE
                WHEN a.NIVEL_RISCO = 'BAIXO'
                THEN 1
                ELSE 0
            END
        ) * 100 / COUNT(*),
        2
    ) AS PCT_BAIXO,

    ROUND(
        AVG(a.SCORE_RISCO),
        2
    ) AS SCORE_MEDIO

FROM SENSORES_OPERACAO s

LEFT JOIN (

    SELECT
        ID_OPERACAO,
        NIVEL_RISCO,
        SCORE_RISCO,
        DATA_ALERTA,

        ROW_NUMBER() OVER (
            PARTITION BY ID_OPERACAO
            ORDER BY DATA_ALERTA DESC
        ) AS RN

    FROM ALERTAS

) a
    ON a.ID_OPERACAO = s.ID
   AND a.RN = 1

GROUP BY
    s.REGIAO;


-- ============================================================
-- 3. RISCO POR TIPO DE OPERAÇÃO
-- Tipo de solo × tipo de pneu × equipamento
-- ============================================================

CREATE OR REPLACE VIEW VW_RISCO_POR_TIPO_OPERACAO AS

SELECT
    s.TIPO_SOLO,
    s.TIPO_PNEU,
    s.EQUIPAMENTO,

    COUNT(*) AS TOTAL_OPERACOES,

    ROUND(
        AVG(a.SCORE_RISCO),
        2
    ) AS SCORE_MEDIO,

    SUM(
        CASE
            WHEN a.NIVEL_RISCO = 'ALTO'
            THEN 1
            ELSE 0
        END
    ) AS QTD_ALTO,

    SUM(
        CASE
            WHEN a.NIVEL_RISCO = 'MEDIO'
            THEN 1
            ELSE 0
        END
    ) AS QTD_MEDIO,

    SUM(
        CASE
            WHEN a.NIVEL_RISCO = 'BAIXO'
            THEN 1
            ELSE 0
        END
    ) AS QTD_BAIXO

FROM SENSORES_OPERACAO s

LEFT JOIN (

    SELECT
        ID_OPERACAO,
        NIVEL_RISCO,
        SCORE_RISCO,
        DATA_ALERTA,

        ROW_NUMBER() OVER (
            PARTITION BY ID_OPERACAO
            ORDER BY DATA_ALERTA DESC
        ) AS RN

    FROM ALERTAS

) a
    ON a.ID_OPERACAO = s.ID
   AND a.RN = 1

GROUP BY
    s.TIPO_SOLO,
    s.TIPO_PNEU,
    s.EQUIPAMENTO;


-- ============================================================
-- 4. TENDÊNCIA DIÁRIA
-- ============================================================

CREATE OR REPLACE VIEW VW_TENDENCIA_DIARIA AS

SELECT
    TRUNC(s.DATA_COLETA) AS DATA,

    COUNT(*) AS TOTAL_OPERACOES,

    ROUND(
        AVG(a.SCORE_RISCO),
        2
    ) AS SCORE_MEDIO,

    SUM(
        CASE
            WHEN a.NIVEL_RISCO = 'ALTO'
            THEN 1
            ELSE 0
        END
    ) AS ALERTAS_ALTO

FROM SENSORES_OPERACAO s

LEFT JOIN (

    SELECT
        ID_OPERACAO,
        NIVEL_RISCO,
        SCORE_RISCO,
        DATA_ALERTA,

        ROW_NUMBER() OVER (
            PARTITION BY ID_OPERACAO
            ORDER BY DATA_ALERTA DESC
        ) AS RN

    FROM ALERTAS

) a
    ON a.ID_OPERACAO = s.ID
   AND a.RN = 1

GROUP BY
    TRUNC(s.DATA_COLETA);


-- ============================================================
-- 5. TOP 10 ALERTAS CRÍTICOS
-- ============================================================

CREATE OR REPLACE VIEW VW_TOP10_ALERTAS_CRITICOS AS

SELECT
    ID_OPERACAO,
    EQUIPAMENTO,
    NIVEL_RISCO,
    SCORE_RISCO,
    PROB_ALTO,
    PROB_MEDIO,
    PROB_BAIXO,
    MENSAGEM_ALERTA,
    DATA_ALERTA

FROM (

    SELECT
        a.ID_OPERACAO,
        a.EQUIPAMENTO,
        a.NIVEL_RISCO,
        a.SCORE_RISCO,
        a.PROB_ALTO,
        a.PROB_MEDIO,
        a.PROB_BAIXO,
        a.MENSAGEM_ALERTA,
        a.DATA_ALERTA,

        ROW_NUMBER() OVER (
            ORDER BY
                a.DATA_ALERTA DESC,
                a.SCORE_RISCO DESC
        ) AS RN

    FROM ALERTAS a

    WHERE a.NIVEL_RISCO = 'ALTO'

)

WHERE RN <= 10;
