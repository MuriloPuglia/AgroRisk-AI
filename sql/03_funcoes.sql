-- =========================================================
-- AGORISK - SPRINT 3
-- ENGENHARIA DE DADOS
-- 03 - FUNCOES ORACLE
-- =========================================================


-- =========================================================
-- 1. SCORE MEDIO POR EQUIPAMENTO
-- =========================================================

CREATE OR REPLACE FUNCTION fn_score_medio_equipamento (
    p_equipamento IN VARCHAR2,
    p_dias        IN NUMBER DEFAULT 30
)
RETURN NUMBER
AS
    v_score_medio NUMBER;
BEGIN

    SELECT ROUND(AVG(score_risco), 2)
    INTO v_score_medio
    FROM risco_operacional
    WHERE equipamento = p_equipamento
      AND data_analise >= SYSDATE - p_dias;

    RETURN NVL(v_score_medio, 0);

EXCEPTION
    WHEN OTHERS THEN
        RETURN -1;
END;
/


-- =========================================================
-- 2. CONTAR OPERACOES DE ALTO RISCO
-- =========================================================

CREATE OR REPLACE FUNCTION fn_contar_alto_risco (
    p_dias IN NUMBER DEFAULT 30
)
RETURN NUMBER
AS
    v_total NUMBER;
BEGIN

    SELECT COUNT(*)
    INTO v_total
    FROM risco_operacional
    WHERE classificacao = 'ALTO'
      AND data_analise >= SYSDATE - p_dias;

    RETURN v_total;

EXCEPTION
    WHEN OTHERS THEN
        RETURN -1;
END;
/


-- =========================================================
-- 3. TAXA DE RISCO ALTO POR EQUIPAMENTO
-- =========================================================

CREATE OR REPLACE FUNCTION fn_taxa_risco_alto (
    p_equipamento IN VARCHAR2,
    p_dias        IN NUMBER DEFAULT 30
)
RETURN NUMBER
AS
    v_total NUMBER;
    v_alto  NUMBER;
BEGIN

    SELECT
        COUNT(*),
        NVL(
            SUM(
                CASE
                    WHEN classificacao = 'ALTO' THEN 1
                    ELSE 0
                END
            ),
            0
        )
    INTO v_total, v_alto
    FROM risco_operacional
    WHERE equipamento = p_equipamento
      AND data_analise >= SYSDATE - p_dias;

    IF v_total = 0 THEN
        RETURN 0;
    END IF;

    RETURN ROUND((v_alto / v_total) * 100, 2);

EXCEPTION
    WHEN OTHERS THEN
        RETURN -1;
END;
/


-- =========================================================
-- 4. OBTER ULTIMO SCORE DE UM EQUIPAMENTO
-- =========================================================

CREATE OR REPLACE FUNCTION fn_ultimo_score_equipamento (
    p_equipamento IN VARCHAR2
)
RETURN NUMBER
AS
    v_score NUMBER;
BEGIN

    SELECT score_risco
    INTO v_score
    FROM (
        SELECT score_risco
        FROM risco_operacional
        WHERE equipamento = p_equipamento
        ORDER BY data_analise DESC, id DESC
    )
    WHERE ROWNUM = 1;

    RETURN v_score;

EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RETURN NULL;

    WHEN OTHERS THEN
        RETURN -1;
END;
/


-- =========================================================
-- 5. VALIDAR CONDICOES DE OPERACAO
-- =========================================================

CREATE OR REPLACE FUNCTION fn_validar_operacao (
    p_umidade_solo   IN NUMBER,
    p_chuva_72h      IN NUMBER,
    p_distancia_agua IN NUMBER
)
RETURN VARCHAR2
AS
    v_resultado VARCHAR2(200);
BEGIN

    IF p_umidade_solo > 80 OR p_chuva_72h > 90 THEN

        v_resultado :=
            'BLOQUEADO: Condicoes climaticas criticas';

    ELSIF p_distancia_agua < 50 THEN

        v_resultado :=
            'BLOQUEADO: Proximidade critica de corpo dagua';

    ELSIF p_umidade_solo > 65
       AND p_distancia_agua < 100 THEN

        v_resultado :=
            'ATENCAO: Operar com extrema cautela';

    ELSE

        v_resultado :=
            'LIBERADO: Condicoes dentro dos parametros';

    END IF;

    RETURN v_resultado;

END;
/
