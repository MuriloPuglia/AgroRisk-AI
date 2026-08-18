import os
import oracledb

def conectar():
    connection = oracledb.connect(
        user=os.getenv("ORACLE_USER"),
        password=os.getenv("ORACLE_PASSWORD"),
        dsn=os.getenv("ORACLE_DSN")
    )

    return connection
  

def contar_registros(cursor, tabela):
    tabelas_permitidas = {
        "sensores_operacao",
        "risco_operacional",
        "alertas"
    }

    if tabela not in tabelas_permitidas:
        raise ValueError("Tabela nao permitida.")

    cursor.execute(f"SELECT COUNT(*) FROM {tabela}")

    return cursor.fetchone()[0]


def contar_legados_risco(cursor):
    cursor.execute("""
        SELECT COUNT(*)
        FROM risco_operacional
        WHERE id_operacao IS NULL
    """)

    return cursor.fetchone()[0]


def contar_legados_alerta(cursor):
    cursor.execute("""
        SELECT COUNT(*)
        FROM alertas
        WHERE id_operacao IS NULL
    """)

    return cursor.fetchone()[0]


def riscos_orfaos(cursor):
    cursor.execute("""
        SELECT COUNT(*)
        FROM risco_operacional r
        WHERE r.id_operacao IS NOT NULL
          AND NOT EXISTS (
              SELECT 1
              FROM sensores_operacao s
              WHERE s.id = r.id_operacao
          )
    """)

    return cursor.fetchone()[0]


def alertas_orfaos(cursor):
    cursor.execute("""
        SELECT COUNT(*)
        FROM alertas a
        WHERE a.id_operacao IS NOT NULL
          AND NOT EXISTS (
              SELECT 1
              FROM sensores_operacao s
              WHERE s.id = a.id_operacao
          )
    """)

    return cursor.fetchone()[0]


def datas_nulas(cursor):
    cursor.execute("""
        SELECT
            (
                SELECT COUNT(*)
                FROM sensores_operacao
                WHERE data_coleta IS NULL
            )
            +
            (
                SELECT COUNT(*)
                FROM risco_operacional
                WHERE data_analise IS NULL
            )
            +
            (
                SELECT COUNT(*)
                FROM alertas
                WHERE data_alerta IS NULL
            )
        FROM dual
    """)

    return cursor.fetchone()[0]


def executar_auditoria():
    connection = None
    cursor = None

    try:
        connection = conectar()
        cursor = connection.cursor()

        total_sensores = contar_registros(
            cursor,
            "sensores_operacao"
        )

        total_riscos = contar_registros(
            cursor,
            "risco_operacional"
        )

        total_alertas = contar_registros(
            cursor,
            "alertas"
        )

        riscos_legados = contar_legados_risco(cursor)
        alertas_legados = contar_legados_alerta(cursor)

        total_riscos_orfaos = riscos_orfaos(cursor)
        total_alertas_orfaos = alertas_orfaos(cursor)

        total_datas_nulas = datas_nulas(cursor)

        print("===================================")
        print("AGORISK - PIPELINE DE AUDITORIA")
        print("===================================")

        print("\nVOLUME HISTORICO")
        print("-----------------------------------")
        print(f"Operacoes armazenadas: {total_sensores}")
        print(f"Scores armazenados: {total_riscos}")
        print(f"Alertas armazenados: {total_alertas}")

        print("\nREGISTROS LEGADOS")
        print("-----------------------------------")
        print(
            f"Scores antigos sem ID_OPERACAO: "
            f"{riscos_legados}"
        )
        print(
            f"Alertas antigos sem ID_OPERACAO: "
            f"{alertas_legados}"
        )

        print("\nINTEGRIDADE REFERENCIAL")
        print("-----------------------------------")
        print(
            f"Riscos orfaos: "
            f"{total_riscos_orfaos}"
        )
        print(
            f"Alertas orfaos: "
            f"{total_alertas_orfaos}"
        )
        print(
            f"Registros com data nula: "
            f"{total_datas_nulas}"
        )

        total_problemas = (
            total_riscos_orfaos
            + total_alertas_orfaos
            + total_datas_nulas
        )

        print("-----------------------------------")

        if total_problemas == 0:
            print("STATUS: OK")
            print("Integridade historica validada.")
        else:
            print("STATUS: ATENCAO")
            print(
                f"Problemas encontrados: "
                f"{total_problemas}"
            )

    except oracledb.Error as erro:
        print("Erro ao acessar Oracle:")
        print(erro)

    except ValueError as erro:
        print("Erro de validacao:")
        print(erro)

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


if __name__ == "__main__":
    executar_auditoria()
