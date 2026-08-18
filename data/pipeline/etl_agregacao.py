import os
import oracledb


def conectar():
    connection = oracledb.connect(
        user=os.getenv("ORACLE_USER"),
        password=os.getenv("ORACLE_PASSWORD"),
        dsn=os.getenv("ORACLE_DSN")
    )

    return connection


def resumo_geral(cursor):
    cursor.execute("""
        SELECT
            COUNT(*) AS total_analises,
            ROUND(AVG(score_risco), 2) AS score_medio,
            MIN(score_risco) AS menor_score,
            MAX(score_risco) AS maior_score,
            NVL(
                SUM(
                    CASE
                        WHEN classificacao = 'ALTO' THEN 1
                        ELSE 0
                    END
                ),
                0
            ) AS total_alto
        FROM risco_operacional
    """)

    return cursor.fetchone()


def agregacao_por_equipamento(cursor):
    cursor.execute("""
        SELECT
            equipamento,
            COUNT(*) AS total_analises,
            ROUND(AVG(score_risco), 2) AS score_medio,
            MIN(score_risco) AS menor_score,
            MAX(score_risco) AS maior_score,
            NVL(
                SUM(
                    CASE
                        WHEN classificacao = 'ALTO' THEN 1
                        ELSE 0
                    END
                ),
                0
            ) AS total_alto
        FROM risco_operacional
        GROUP BY equipamento
        ORDER BY score_medio DESC
    """)

    return cursor.fetchall()


def agregacao_por_classificacao(cursor):
    cursor.execute("""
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
            END
    """)

    return cursor.fetchall()


def executar_agregacao():
    connection = None
    cursor = None

    try:
        connection = conectar()
        cursor = connection.cursor()

        geral = resumo_geral(cursor)
        equipamentos = agregacao_por_equipamento(cursor)
        classificacoes = agregacao_por_classificacao(cursor)

        print("===================================")
        print("AGORISK - PIPELINE DE AGREGACAO")
        print("===================================")

        print("\nRESUMO GERAL")
        print("-----------------------------------")
        print(f"Total de analises: {geral[0]}")
        print(f"Score medio: {geral[1]}")
        print(f"Menor score: {geral[2]}")
        print(f"Maior score: {geral[3]}")
        print(f"Total alto risco: {geral[4]}")

        print("\nRESUMO POR EQUIPAMENTO")
        print("-----------------------------------")

        for equipamento in equipamentos:
            print(
                f"{equipamento[0]} | "
                f"Analises: {equipamento[1]} | "
                f"Media: {equipamento[2]} | "
                f"Min: {equipamento[3]} | "
                f"Max: {equipamento[4]} | "
                f"Alto risco: {equipamento[5]}"
            )

        print("\nDISTRIBUICAO POR CLASSIFICACAO")
        print("-----------------------------------")

        for classificacao in classificacoes:
            print(
                f"{classificacao[0]} | "
                f"Total: {classificacao[1]} | "
                f"Score medio: {classificacao[2]}"
            )

        print("-----------------------------------")
        print("STATUS: OK")
        print("Agregacao concluida com sucesso.")

    except oracledb.Error as erro:
        print("Erro ao acessar Oracle:")
        print(erro)

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


if __name__ == "__main__":
    executar_agregacao()
