# data/pipeline/etl_validacao.py

import os
from datetime import datetime

import pandas as pd


# ============================================================
# CONFIGURAÇÕES
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

DATA_DIR = os.path.join(
    BASE_DIR,
    "data"
)

DATASET_ENTRADA = os.path.join(
    DATA_DIR,
    "dataset_agrorisk.csv"
)

DATASET_SAIDA = os.path.join(
    DATA_DIR,
    "dataset_agrorisk_validado.csv"
)

RELATORIO_TXT = os.path.join(
    DATA_DIR,
    "relatorio_validacao.txt"
)

RELATORIO_CSV = os.path.join(
    DATA_DIR,
    "relatorio_validacao.csv"
)


# ============================================================
# COLUNAS
# ============================================================

COLUNAS_NUMERICAS = [
    "chuva_72h",
    "umidade_solo",
    "declividade",
    "distancia_agua",
    "temperatura",
    "peso_equipamento",
    "hora_operacao",
    "historico_atolamentos",
]

COLUNAS_CATEGORICAS = [
    "equipamento",
    "tipo_solo",
    "tipo_pneu",
    "nivel_risco",
    "regiao",
    "cidade_gleba",
    "fonte_dados",
    "data_coleta",
]


# ============================================================
# LIMITES FÍSICOS / OPERACIONAIS
# ============================================================

LIMITES = {
    "chuva_72h": (0, 1000),
    "umidade_solo": (0, 100),
    "declividade": (0, 90),
    "distancia_agua": (0, 10000),
    "temperatura": (-20, 60),
    "peso_equipamento": (0, 100000),
    "hora_operacao": (0, 23),
    "historico_atolamentos": (0, 100),
}


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================

def garantir_coluna_regiao(df):
    """
    Garante a existência da coluna de região.

    Caso o dataset não possua região, utiliza Gleba_A como
    valor padrão, conforme a estrutura atual do projeto.
    """

    if "regiao" not in df.columns:

        if "cidade_gleba" in df.columns:

            df["regiao"] = (
                df["cidade_gleba"]
                .fillna("Gleba_A")
            )

        else:

            df["regiao"] = "Gleba_A"

    else:

        df["regiao"] = (
            df["regiao"]
            .fillna("Gleba_A")
        )

    return df


def tratar_duplicatas(df):
    """
    Detecta duplicatas completas e também duplicatas de ID.

    A primeira ocorrência é preservada.
    """

    duplicatas_linha = df.duplicated(
        keep="first"
    )

    if "id" in df.columns:

        duplicatas_id = df.duplicated(
            subset=["id"],
            keep="first"
        )

        duplicatas = (
            duplicatas_linha |
            duplicatas_id
        )

    else:

        duplicatas = duplicatas_linha

    quantidade = int(
        duplicatas.sum()
    )

    df = df.loc[
        ~duplicatas
    ].copy()

    return df, quantidade


def converter_numericos(df):
    """
    Converte as colunas numéricas.
    Valores inválidos são transformados em NaN
    e posteriormente tratados pela imputação.
    """

    for coluna in COLUNAS_NUMERICAS:

        if coluna in df.columns:

            df[coluna] = pd.to_numeric(
                df[coluna],
                errors="coerce"
            )

    return df


def tratar_outliers(df):
    """
    Trata valores fora dos limites físicos/operacionais
    por clipping.

    Retorna:
        df tratado
        quantidade total de células ajustadas
        quantidade por coluna
    """

    total_tratados = 0
    tratados_por_coluna = {}

    for coluna, (minimo, maximo) in LIMITES.items():

        if coluna not in df.columns:
            continue

        antes = df[coluna].copy()

        df[coluna] = df[coluna].clip(
            lower=minimo,
            upper=maximo
        )

        quantidade = int(
            (
                antes.notna() &
                (
                    (antes < minimo) |
                    (antes > maximo)
                )
            ).sum()
        )

        tratados_por_coluna[coluna] = quantidade

        total_tratados += quantidade

    return (
        df,
        total_tratados,
        tratados_por_coluna
    )


def tratar_nulos(df):
    """
    Trata valores faltantes:

    - Numéricos: mediana do dataset.
    - Categóricos: moda.
    - Caso não exista moda: 'desconhecido'.
    """

    nulos_antes = int(
        df.isna().sum().sum()
    )

    nulos_por_coluna = {}

    # --------------------------------------------------------
    # Numéricos
    # --------------------------------------------------------

    for coluna in COLUNAS_NUMERICAS:

        if coluna not in df.columns:
            continue

        quantidade = int(
            df[coluna].isna().sum()
        )

        if quantidade == 0:
            continue

        mediana = df[coluna].median()

        if pd.isna(mediana):
            mediana = 0

        df[coluna] = df[coluna].fillna(
            mediana
        )

        nulos_por_coluna[coluna] = {
            "quantidade": quantidade,
            "metodo": f"mediana ({mediana})"
        }

    # --------------------------------------------------------
    # Categóricos
    # --------------------------------------------------------

    for coluna in COLUNAS_CATEGORICAS:

        if coluna not in df.columns:
            continue

        quantidade = int(
            df[coluna].isna().sum()
        )

        if quantidade == 0:
            continue

        moda = df[coluna].mode(
            dropna=True
        )

        if len(moda) > 0:

            valor = moda.iloc[0]
            metodo = f"moda ({valor})"

        else:

            valor = "desconhecido"
            metodo = "valor padrão (desconhecido)"

        df[coluna] = df[coluna].fillna(
            valor
        )

        nulos_por_coluna[coluna] = {
            "quantidade": quantidade,
            "metodo": metodo
        }

    nulos_depois = int(
        df.isna().sum().sum()
    )

    nulos_corrigidos = (
        nulos_antes -
        nulos_depois
    )

    return (
        df,
        nulos_corrigidos,
        nulos_por_coluna
    )


# ============================================================
# VALIDAÇÃO PRINCIPAL
# ============================================================

def validar_dataset():

    inicio = datetime.now()

    print("=" * 70)
    print("ETL DE VALIDAÇÃO")
    print("=" * 70)

    # --------------------------------------------------------
    # Carregamento
    # --------------------------------------------------------

    if not os.path.exists(
        DATASET_ENTRADA
    ):

        raise FileNotFoundError(
            f"Dataset não encontrado: "
            f"{DATASET_ENTRADA}"
        )

    df = pd.read_csv(
        DATASET_ENTRADA
    )

    registros_iniciais = len(df)

    print(
        f"Registros iniciais: "
        f"{registros_iniciais}"
    )

    # --------------------------------------------------------
    # Região
    # --------------------------------------------------------

    df = garantir_coluna_regiao(
        df
    )

    # --------------------------------------------------------
    # Conversão numérica
    # --------------------------------------------------------

    df = converter_numericos(
        df
    )

    # --------------------------------------------------------
    # Duplicatas
    # --------------------------------------------------------

    df, duplicatas_removidas = (
        tratar_duplicatas(df)
    )

    print(
        f"Duplicatas removidas: "
        f"{duplicatas_removidas}"
    )

    # --------------------------------------------------------
    # Outliers
    # --------------------------------------------------------

    (
        df,
        outliers_tratados,
        outliers_por_coluna
    ) = tratar_outliers(df)

    print(
        f"Outliers tratados: "
        f"{outliers_tratados}"
    )

    # --------------------------------------------------------
    # Nulos
    # --------------------------------------------------------

    (
        df,
        nulos_corrigidos,
        nulos_por_coluna
    ) = tratar_nulos(df)

    print(
        f"Nulos corrigidos: "
        f"{nulos_corrigidos}"
    )

    # --------------------------------------------------------
    # Verificação final
    # --------------------------------------------------------

    nulos_restantes = int(
        df.isna().sum().sum()
    )

    registros_finais = len(df)

    print(
        f"Registros finais: "
        f"{registros_finais}"
    )

    print(
        f"Nulos restantes: "
        f"{nulos_restantes}"
    )

    # --------------------------------------------------------
    # Salvar dataset validado
    # --------------------------------------------------------

    df.to_csv(
        DATASET_SAIDA,
        index=False,
        encoding="utf-8-sig"
    )

    # ========================================================
    # RELATÓRIO CSV
    # ========================================================

    relatorio = pd.DataFrame(
        [
            {
                "indicador": "registros_iniciais",
                "valor": registros_iniciais
            },
            {
                "indicador": "registros_finais",
                "valor": registros_finais
            },
            {
                "indicador": "duplicatas_removidas",
                "valor": duplicatas_removidas
            },
            {
                "indicador": "nulos_corrigidos",
                "valor": nulos_corrigidos
            },
            {
                "indicador": "nulos_restantes",
                "valor": nulos_restantes
            },
            {
                "indicador": "outliers_tratados",
                "valor": outliers_tratados
            },
        ]
    )

    relatorio.to_csv(
        RELATORIO_CSV,
        index=False,
        encoding="utf-8-sig"
    )

    # ========================================================
    # RELATÓRIO TXT
    # ========================================================

    fim = datetime.now()

    duracao = (
        fim - inicio
    ).total_seconds()

    linhas = []

    linhas.append(
        "RELATÓRIO DE VALIDAÇÃO DO DATASET"
    )

    linhas.append(
        "=" * 50
    )

    linhas.append(
        f"Data/hora: {fim.strftime('%Y-%m-%d %H:%M:%S')}"
    )

    linhas.append(
        f"Tempo de execução: {duracao:.2f} segundos"
    )

    linhas.append("")

    linhas.append(
        "RESUMO"
    )

    linhas.append(
        f"Registros iniciais: {registros_iniciais}"
    )

    linhas.append(
        f"Registros finais: {registros_finais}"
    )

    linhas.append(
        f"Duplicatas removidas: {duplicatas_removidas}"
    )

    linhas.append(
        f"Nulos corrigidos: {nulos_corrigidos}"
    )

    linhas.append(
        f"Nulos restantes: {nulos_restantes}"
    )

    linhas.append(
        f"Outliers tratados: {outliers_tratados}"
    )

    linhas.append("")

    # --------------------------------------------------------
    # Nulos
    # --------------------------------------------------------

    linhas.append(
        "TRATAMENTO DE NULOS"
    )

    linhas.append(
        "-" * 50
    )

    if nulos_por_coluna:

        for coluna, dados in (
            nulos_por_coluna.items()
        ):

            linhas.append(
                f"{coluna}: "
                f"{dados['quantidade']} "
                f"corrigidos - "
                f"{dados['metodo']}"
            )

    else:

        linhas.append(
            "Nenhum valor nulo precisou ser corrigido."
        )

    linhas.append("")

    # --------------------------------------------------------
    # Outliers
    # --------------------------------------------------------

    linhas.append(
        "TRATAMENTO DE OUTLIERS"
    )

    linhas.append(
        "-" * 50
    )

    for coluna, quantidade in (
        outliers_por_coluna.items()
    ):

        linhas.append(
            f"{coluna}: {quantidade} valores ajustados"
        )

    linhas.append("")

    # --------------------------------------------------------
    # Limites utilizados
    # --------------------------------------------------------

    linhas.append(
        "LIMITES UTILIZADOS"
    )

    linhas.append(
        "-" * 50
    )

    for coluna, (
        minimo,
        maximo
    ) in LIMITES.items():

        linhas.append(
            f"{coluna}: "
            f"{minimo} até {maximo}"
        )

    linhas.append("")

    # --------------------------------------------------------
    # Status
    # --------------------------------------------------------

    if nulos_restantes == 0:

        status = "APROVADO"

    else:

        status = "REVISAR"

    linhas.append(
        f"STATUS FINAL: {status}"
    )

    with open(
        RELATORIO_TXT,
        "w",
        encoding="utf-8"
    ) as arquivo:

        arquivo.write(
            "\n".join(linhas)
        )


    print("\n" + "=" * 70)
    print("VALIDAÇÃO CONCLUÍDA")
    print("=" * 70)

    print(
        f"Dataset validado: "
        f"{DATASET_SAIDA}"
    )

    print(
        f"Relatório TXT: "
        f"{RELATORIO_TXT}"
    )

    print(
        f"Relatório CSV: "
        f"{RELATORIO_CSV}"
    )

    return df



if __name__ == "__main__":

    validar_dataset()
