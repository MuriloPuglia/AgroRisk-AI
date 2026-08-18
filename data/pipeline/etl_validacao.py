import os
import oracledb


def conectar():
    connection = oracledb.connect(
        user=os.getenv("ORACLE_USER"),
        password=os.getenv("ORACLE_PASSWORD"),
        dsn=os.getenv("ORACLE_DSN")
    )

    return connection


def validar_sensores(cursor):
    cursor.execute("""
        SELECT COUNT(*)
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
                AND nivel_risco NOT IN ('BAIXO', 'MEDIO', 'ALTO')
           )
    """)

    return cursor.fetchone()[0]


def validar_riscos(cursor):
    cursor.execute("""
        SELECT COUNT(*)
        FROM risco_operacional
        WHERE score_risco < 0
           OR score_risco > 100
           OR classificacao NOT IN (
               'BAIXO',
               'MEDIO',
               'ALTO'
           )
    """)

    return cursor.fetchone()[0]


def validar_alertas(cursor):
    cursor.execute("""
        SELECT COUNT(*)
        FROM alertas
        WHERE nivel_alerta NOT IN (
            'BAIXO',
            'MODERADO',
            'CRITICO'
        )
    """)

    return cursor.fetchone()[0]


def verificar_nulos(cursor):
    cursor.execute("""
        SELECT COUNT(*)
        FROM sensores_operacao
        WHERE equipamento IS NULL
           OR chuva_72h IS NULL
           OR umidade_solo IS NULL
           OR declividade IS NULL
           OR distancia_agua IS NULL
           OR temperatura IS NULL
           OR tipo_solo IS NULL
           OR tipo_pneu IS NULL
    """)

    return cursor.fetchone()[0]


def executar_validacao():
    connection = None
    cursor = None

    try:
        connection = conectar()
        cursor = connection.cursor()

        sensores_invalidos = validar_sensores(cursor)
        riscos_invalidos = validar_riscos(cursor)
        alertas_invalidos = validar_alertas(cursor)
        registros_nulos = verificar_nulos(cursor)

        print("===================================")
        print("AGORISK - PIPELINE DE VALIDACAO")
        print("===================================")

        print(f"Sensores invalidos: {sensores_invalidos}")
        print(f"Riscos invalidos: {riscos_invalidos}")
        print(f"Alertas invalidos: {alertas_invalidos}")
        print(
            f"Registros com dados obrigatorios nulos: "
            f"{registros_nulos}"
        )

        total_problemas = (
            sensores_invalidos
            + riscos_invalidos
            + alertas_invalidos
            + registros_nulos
        )

        print("-----------------------------------")

        if total_problemas == 0:
            print("STATUS: OK")
            print("Integridade dos dados validada.")
        else:
            print("STATUS: ATENCAO")
            print(
                f"Total de problemas encontrados: "
                f"{total_problemas}"
            )

    except oracledb.Error as erro:
        print("Erro ao acessar Oracle:")
        print(erro)

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


if __name__ == "__main__":
    executar_validacao()
