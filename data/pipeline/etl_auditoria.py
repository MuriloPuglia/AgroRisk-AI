# -*- coding: utf-8 -*-
"""
etl_auditoria.py
----------------
Pipeline de Auditoria, Rastreabilidade e Hash SHA-256
do projeto AgroRisk-AI - Sprint 4.

Registra:
- data de ingestão;
- origem dos dados;
- versão dos dados;
- usuário responsável pela ingestão;
- hash SHA-256 dos campos de entrada.
"""

import hashlib
from datetime import datetime
from pathlib import Path

import pandas as pd


# ============================================================
# CONFIGURAÇÃO
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data"
RELATORIOS_DIR = DATA_DIR / "relatorios"

RELATORIOS_DIR.mkdir(
    parents=True,
    exist_ok=True
)

INPUT_CSV = (
    DATA_DIR /
    "dataset_agrorisk_validado.csv"
)

if not INPUT_CSV.exists():
    INPUT_CSV = (
        DATA_DIR /
        "dataset_agrorisk.csv"
    )

OUTPUT_AUDITORIA_CSV = (
    DATA_DIR /
    "dataset_agrorisk_auditado.csv"
)


# ============================================================
# HASH SHA-256
# ============================================================

def gerar_hash_sha256(row) -> str:
    """
    Gera SHA-256 determinístico a partir dos campos
    de entrada relevantes do registro.
    """

    campos = [
        "id",
        "equipamento",
        "chuva_72h",
        "umidade_solo",
        "declividade",
        "distancia_agua",
        "temperatura",
        "tipo_solo",
        "tipo_pneu",
        "peso_equipamento",
        "hora_operacao",
        "historico_atolamentos",
        "fonte_dados",
        "data_coleta",
        "nivel_risco",
        "regiao"
    ]

    conteudo = "|".join(
        str(row.get(campo, ""))
        for campo in campos
    )

    return hashlib.sha256(
        conteudo.encode("utf-8")
    ).hexdigest()


# ============================================================
# FUNÇÃO PRINCIPAL
# ============================================================

def executar_auditoria():

    print("=" * 65)
    print(
        "  ETL [3/3] — Auditoria e "
        "Rastreabilidade SHA-256 (AgroRisk)"
    )
    print("=" * 65)

    if not INPUT_CSV.exists():

        print(
            f"❌ Arquivo de entrada não encontrado: "
            f"{INPUT_CSV}"
        )

        return False

    df = pd.read_csv(INPUT_CSV)

    # --------------------------------------------------------
    # METADADOS DE AUDITORIA
    # --------------------------------------------------------

    data_agora = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    df["data_ingestao"] = data_agora

    df["origem"] = "pipeline_etl_v4"

    df["versao_dado"] = (
        "1.0.0"
    )

    import os

    df["usuario_ingestao"] = os.getenv(
    "AGRORISK_USUARIO",
    "rm570058_ana"
)

    # --------------------------------------------------------
    # HASH INDIVIDUAL
    # --------------------------------------------------------

    df["hash_registro"] = df.apply(
        gerar_hash_sha256,
        axis=1
    )

    # --------------------------------------------------------
    # SALVAMENTO
    # --------------------------------------------------------

    df.to_csv(
        OUTPUT_AUDITORIA_CSV,
        index=False,
        encoding="utf-8"
    )

    # --------------------------------------------------------
    # RESULTADO
    # --------------------------------------------------------

    print(
        "✅ Auditoria e Hashing concluídos "
        "com sucesso!"
    )

    print(
        f"   • Total de Registros Auditados : "
        f"{len(df)}"
    )

    print(
        "   • Algoritmo de Hash            : "
        "SHA-256"
    )

    print(
        f"   • Data de Ingestão              : "
        f"{data_agora}"
    )

    print(
        f"   • Origem                        : "
        f"pipeline_etl_v4"
    )

    print(
        f"   • Versão                        : "
        f"1.0.0"
    )

    print(
        f"   • Usuário                       : "
        f"rm570058_ana"
    )

    print(
        f"   • Output Auditado               : "
        f"{OUTPUT_AUDITORIA_CSV}\n"
    )

    return True


if __name__ == "__main__":
    executar_auditoria()
