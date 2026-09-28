-- Adiciona os metadados de reconhecimento dos alertas.
-- Pode ser executado novamente: cada coluna e verificada antes da inclusao.
DECLARE
    v_total PLS_INTEGER;
BEGIN
    SELECT COUNT(*)
      INTO v_total
      FROM USER_TAB_COLUMNS
     WHERE TABLE_NAME = 'ALERTAS'
       AND COLUMN_NAME = 'RECONHECIDO_POR';

    IF v_total = 0 THEN
        EXECUTE IMMEDIATE 'ALTER TABLE ALERTAS ADD (RECONHECIDO_POR VARCHAR2(128))';
    END IF;

    SELECT COUNT(*)
      INTO v_total
      FROM USER_TAB_COLUMNS
     WHERE TABLE_NAME = 'ALERTAS'
       AND COLUMN_NAME = 'RECONHECIDO_EM';

    IF v_total = 0 THEN
        EXECUTE IMMEDIATE 'ALTER TABLE ALERTAS ADD (RECONHECIDO_EM TIMESTAMP WITH TIME ZONE)';
    END IF;
END;
/
