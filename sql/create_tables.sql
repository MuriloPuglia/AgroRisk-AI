-- =========================================
-- CREATE TABLES - AGRORISK AI
-- Sprint 3 — Sompo Challenge
-- =========================================

-- Tabela principal de leitura dos sensores IoT e entrada manual
-- Inclui todas as variáveis utilizadas pelo modelo de Machine Learning
CREATE TABLE SENSORES_OPERACAO (
    ID               NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    EQUIPAMENTO      VARCHAR2(50)  NOT NULL,
    CHUVA_72H        NUMBER(5,1),           -- mm acumulado nas últimas 72h
    UMIDADE_SOLO     NUMBER(5,1),           -- % de umidade
    DECLIVIDADE      NUMBER(4,1),           -- graus
    DISTANCIA_AGUA   NUMBER(7,1),           -- metros
    TEMPERATURA      NUMBER(4,1),           -- graus Celsius
    TIPO_SOLO        VARCHAR2(20),          -- argiloso | franco | arenoso
    TIPO_PNEU        VARCHAR2(20),          -- padrao | esteira | alta_flutuacao
    PESO_EQUIPAMENTO NUMBER(7),             -- kg
    HORA_OPERACAO    NUMBER(2),             -- hora do dia (8-16)
    HIST_ATOLAMENTOS NUMBER(2) DEFAULT 0,   -- ocorrências históricas na área
    FONTE_DADOS      VARCHAR2(10) DEFAULT 'MANUAL', -- MANUAL | IOT | API
    REGIAO VARCHAR2(100), -- região geográfica da operação
    DATA_COLETA      TIMESTAMP DEFAULT SYSTIMESTAMP,
    NIVEL_RISCO      VARCHAR2(10)           -- BAIXO | MEDIO | ALTO (gerado pelo modelo)
);

-- Tabela de alertas gerados pelo modelo preditivo
CREATE TABLE ALERTAS (
    ID_ALERTA        NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ID_OPERACAO      NUMBER REFERENCES SENSORES_OPERACAO(ID),
    EQUIPAMENTO      VARCHAR2(50),
    NIVEL_RISCO      VARCHAR2(10),
    SCORE_RISCO      NUMBER(5,1),           -- 0 a 100
    PROB_ALTO        NUMBER(5,1),           -- probabilidade classe ALTO (%)
    PROB_MEDIO       NUMBER(5,1),           -- probabilidade classe MEDIO (%)
    PROB_BAIXO       NUMBER(5,1),           -- probabilidade classe BAIXO (%)
    MENSAGEM_ALERTA  VARCHAR2(500),
    DATA_ALERTA      TIMESTAMP DEFAULT SYSTIMESTAMP,
    RECONHECIDO_POR  VARCHAR2(128),
    RECONHECIDO_EM   TIMESTAMP WITH TIME ZONE
);

-- Tabela de análises de risco consolidadas por equipamento/período
CREATE TABLE RISCO_OPERACIONAL (
    ID_RISCO         NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    EQUIPAMENTO      VARCHAR2(50),
    SCORE_RISCO      NUMBER(5,1),           -- score médio do período
    SCORE_MAX        NUMBER(5,1),           -- pior score registrado
    CLASSIFICACAO    VARCHAR2(10),          -- classificação dominante
    QTD_ALERTAS_ALTO NUMBER(5) DEFAULT 0,
    QTD_ALERTAS_MED  NUMBER(5) DEFAULT 0,
    QTD_ALERTAS_BAIX NUMBER(5) DEFAULT 0,
    DATA_INICIO      TIMESTAMP,
    DATA_FIM         TIMESTAMP,
    DATA_ANALISE     TIMESTAMP DEFAULT SYSTIMESTAMP
);
