-- =========================================================
-- AGRORISK - SPRINT 3
-- ENGENHARIA DE DADOS
-- 04 - VIEWS ANALITICAS
-- =========================================================


-- =========================================================
-- 1. RESUMO DE RISCO POR EQUIPAMENTO
-- =========================================================

CREATE OR REPLACE VIEW vw_risco_equipamentos AS
SELECT
    equipamento,
    COUNT(*) AS total_analises,

    SUM(
        CASE
            WHEN classificacao = 'ALTO' THEN 1
            ELSE 0
        END
    ) AS total_alto,

    SUM(
        CASE
            WHEN classificacao = 'MEDIO' THEN 1
            ELSE 0
        END
    ) AS total_medio,

    SUM(
        CASE
            WHEN classificacao = 'BAIXO' THEN 1
            ELSE 0
        END
    ) AS total_baixo,

    ROUND(AVG(score_risco), 2) AS score_medio,

    MIN(score_risco) AS menor_score,

    MAX(score_risco) AS maior_score

FROM risco_operacional

GROUP BY equipamento;


-- =========================================================
-- 2. DASHBOARD DE RISCO
-- =========================================================

CREATE OR REPLACE VIEW vw_dashboard_risco AS
SELECT
    classificacao,

    COUNT(*) AS total_analises,

    ROUND(AVG(score_risco), 2) AS score_medio,

    MIN(score_risco) AS score_minimo,

    MAX(score_risco) AS score_maximo

FROM risco_operacional

GROUP BY classificacao;


-- =========================================================
-- 3. ALERTAS CRITICOS
-- =========================================================

CREATE OR REPLACE VIEW vw_alertas_criticos AS
SELECT
    id,
    equipamento,
    nivel_alerta,
    mensagem,
    data_alerta,
    id_operacao

FROM alertas

WHERE nivel_alerta = 'CRITICO';


-- =========================================================
-- 4. RESUMO DOS SENSORES POR EQUIPAMENTO
-- =========================================================

CREATE OR REPLACE VIEW vw_resumo_sensores AS
SELECT
    equipamento,

    COUNT(*) AS total_coletas,

    ROUND(AVG(chuva_72h), 2) AS chuva_media,

    ROUND(AVG(umidade_solo), 2) AS umidade_media,

    ROUND(AVG(declividade), 2) AS declividade_media,

    ROUND(AVG(distancia_agua), 2) AS distancia_media_agua,

    ROUND(AVG(temperatura), 2) AS temperatura_media,

    MIN(data_coleta) AS primeira_coleta,

    MAX(data_coleta) AS ultima_coleta

FROM sensores_operacao

GROUP BY equipamento;


-- =========================================================
-- 5. ULTIMO RISCO DE CADA EQUIPAMENTO
-- =========================================================

CREATE OR REPLACE VIEW vw_ultimo_risco_equipamento AS
SELECT
    id,
    equipamento,
    score_risco,
    classificacao,
    recomendacao,
    data_analise,
    id_operacao

FROM (
    SELECT
        r.*,

        ROW_NUMBER() OVER (
            PARTITION BY equipamento
            ORDER BY data_analise DESC, id DESC
        ) AS rn

    FROM risco_operacional r
)

WHERE rn = 1;
