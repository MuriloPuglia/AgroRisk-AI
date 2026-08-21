-- =========================================================
-- AGRORISK - SPRINT 3
-- ENGENHARIA DE DADOS
-- 05 - QUERIES PARA DASHBOARD
-- =========================================================


-- =========================================================
-- 1. INDICADORES GERAIS
-- =========================================================

SELECT
    COUNT(*) AS total_analises,
    ROUND(AVG(score_risco), 2) AS score_medio,
    MIN(score_risco) AS menor_score,
    MAX(score_risco) AS maior_score,
    SUM(
        CASE
            WHEN classificacao = 'ALTO' THEN 1
            ELSE 0
        END
    ) AS total_alto_risco
FROM risco_operacional;


-- =========================================================
-- 2. DISTRIBUICAO POR NIVEL DE RISCO
-- =========================================================

SELECT
    classificacao,
    COUNT(*) AS total,
    ROUND(AVG(score_risco), 2) AS score_medio
FROM risco_operacional
GROUP BY classificacao
ORDER BY
    CASE classificacao
        WHEN 'ALTO' THEN 1
        WHEN 'MEDIO' THEN 2
        WHEN 'BAIXO' THEN 3
        ELSE 4
    END;


-- =========================================================
-- 3. EQUIPAMENTOS COM MAIOR RISCO
-- =========================================================

SELECT
    equipamento,
    total_analises,
    total_alto,
    total_medio,
    total_baixo,
    score_medio,
    maior_score
FROM vw_risco_equipamentos
ORDER BY score_medio DESC;


-- =========================================================
-- 4. ULTIMO RISCO DE CADA EQUIPAMENTO
-- =========================================================

SELECT
    equipamento,
    score_risco,
    classificacao,
    recomendacao,
    data_analise,
    id_operacao
FROM vw_ultimo_risco_equipamento
ORDER BY score_risco DESC;


-- =========================================================
-- 5. ALERTAS CRITICOS
-- =========================================================

SELECT
    equipamento,
    nivel_alerta,
    mensagem,
    data_alerta,
    id_operacao
FROM vw_alertas_criticos
ORDER BY data_alerta DESC;


-- =========================================================
-- 6. ULTIMAS 10 ANALISES
-- =========================================================

SELECT *
FROM (
    SELECT
        id,
        equipamento,
        score_risco,
        classificacao,
        recomendacao,
        data_analise,
        id_operacao
    FROM risco_operacional
    ORDER BY data_analise DESC, id DESC
)
WHERE ROWNUM <= 10;


-- =========================================================
-- 7. TOTAL DE ALERTAS POR NIVEL
-- =========================================================

SELECT
    nivel_alerta,
    COUNT(*) AS total_alertas
FROM alertas
GROUP BY nivel_alerta
ORDER BY total_alertas DESC;


-- =========================================================
-- 8. MEDIAS DOS SENSORES
-- =========================================================

SELECT
    ROUND(AVG(chuva_72h), 2) AS chuva_media,
    ROUND(AVG(umidade_solo), 2) AS umidade_media,
    ROUND(AVG(declividade), 2) AS declividade_media,
    ROUND(AVG(distancia_agua), 2) AS distancia_media_agua,
    ROUND(AVG(temperatura), 2) AS temperatura_media
FROM sensores_operacao;


-- =========================================================
-- 9. DISTRIBUICAO DOS DADOS DE SENSORES POR NIVEL
-- =========================================================

SELECT
    nivel_risco,
    COUNT(*) AS total_operacoes,
    ROUND(AVG(umidade_solo), 2) AS umidade_media,
    ROUND(AVG(chuva_72h), 2) AS chuva_media,
    ROUND(AVG(declividade), 2) AS declividade_media
FROM sensores_operacao
WHERE nivel_risco IS NOT NULL
GROUP BY nivel_risco
ORDER BY
    CASE nivel_risco
        WHEN 'ALTO' THEN 1
        WHEN 'MEDIO' THEN 2
        WHEN 'BAIXO' THEN 3
        ELSE 4
    END;


-- =========================================================
-- 10. ANALISES DE ALTO RISCO
-- =========================================================

SELECT
    equipamento,
    score_risco,
    classificacao,
    recomendacao,
    data_analise,
    id_operacao
FROM risco_operacional
WHERE classificacao = 'ALTO'
ORDER BY score_risco DESC, data_analise DESC;
