-- =========================================================
-- AGORISK - SPRINT 3
-- ENGENHARIA DE DADOS
-- 02 - PROCEDURES DE PERSISTENCIA
-- =========================================================


-- =========================================================
-- 1. INSERIR LEITURA / OPERACAO
-- =========================================================

CREATE OR REPLACE PROCEDURE sp_inserir_operacao (
    p_equipamento      IN VARCHAR2,
    p_chuva_72h        IN NUMBER,
    p_umidade_solo     IN NUMBER,
    p_declividade      IN NUMBER,
    p_distancia_agua   IN NUMBER,
    p_temperatura      IN NUMBER,
    p_tipo_solo        IN VARCHAR2,
    p_tipo_pneu        IN VARCHAR2,
    p_nivel_risco      IN VARCHAR2 DEFAULT NULL,
    p_id_gerado        OUT NUMBER
)
AS
BEGIN

    INSERT INTO sensores_operacao (
        equipamento,
        chuva_72h,
        umidade_solo,
        declividade,
        distancia_agua,
        temperatura,
        tipo_solo,
        tipo_pneu,
        nivel_risco
    )
    VALUES (
        p_equipamento,
        p_chuva_72h,
        p_umidade_solo,
        p_declividade,
        p_distancia_agua,
        p_temperatura,
        p_tipo_solo,
        p_tipo_pneu,
        p_nivel_risco
    )
    RETURNING id INTO p_id_gerado;

EXCEPTION
    WHEN OTHERS THEN
        RAISE;
END;
/


-- =========================================================
-- 2. SALVAR RESULTADO DO MODELO
-- RELACIONADO A UMA OPERACAO EXISTENTE
-- =========================================================

CREATE OR REPLACE PROCEDURE sp_inserir_risco (
    p_id_operacao      IN NUMBER,
    p_score_risco      IN NUMBER,
    p_classificacao    IN VARCHAR2,
    p_recomendacao     IN VARCHAR2,
    p_id_gerado        OUT NUMBER
)
AS
    v_equipamento sensores_operacao.equipamento%TYPE;

BEGIN

    -- Busca o equipamento correspondente a operacao
    SELECT equipamento
    INTO v_equipamento
    FROM sensores_operacao
    WHERE id = p_id_operacao;

    -- Salva o resultado do modelo
    INSERT INTO risco_operacional (
        equipamento,
        score_risco,
        classificacao,
        recomendacao,
        id_operacao
    )
    VALUES (
        v_equipamento,
        p_score_risco,
        p_classificacao,
        p_recomendacao,
        p_id_operacao
    )
    RETURNING id INTO p_id_gerado;

EXCEPTION

    WHEN NO_DATA_FOUND THEN
        RAISE_APPLICATION_ERROR(
            -20001,
            'Operacao informada nao existe.'
        );

    WHEN OTHERS THEN
        RAISE;

END;
/


-- =========================================================
-- 3. SALVAR ALERTA RELACIONADO A UMA OPERACAO
-- =========================================================

CREATE OR REPLACE PROCEDURE sp_inserir_alerta (
    p_id_operacao     IN NUMBER,
    p_nivel_alerta    IN VARCHAR2,
    p_mensagem        IN VARCHAR2,
    p_id_gerado       OUT NUMBER
)
AS
    v_equipamento sensores_operacao.equipamento%TYPE;

BEGIN

    -- Busca o equipamento correspondente a operacao
    SELECT equipamento
    INTO v_equipamento
    FROM sensores_operacao
    WHERE id = p_id_operacao;

    -- Salva o alerta relacionado a operacao
    INSERT INTO alertas (
        equipamento,
        nivel_alerta,
        mensagem,
        id_operacao
    )
    VALUES (
        v_equipamento,
        p_nivel_alerta,
        p_mensagem,
        p_id_operacao
    )
    RETURNING id INTO p_id_gerado;

EXCEPTION

    WHEN NO_DATA_FOUND THEN
        RAISE_APPLICATION_ERROR(
            -20002,
            'Operacao informada nao existe.'
        );

    WHEN OTHERS THEN
        RAISE;

END;
/
