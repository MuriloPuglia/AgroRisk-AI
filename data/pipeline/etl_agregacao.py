# -*- coding: utf-8 -*-
"""
etl_agregacao.py
----------------
Pipeline de Agregação e Consolidação Operacional
do projeto AgroRisk-AI - Sprint 4.

Agrupa operações por:
- equipamento;
- tipo de solo;
- faixa de score.

Os resultados são exportados para data/agregados/.
"""

from pathlib import Path

import pandas as pd


# ============================================================
# CONFIGURAÇÃO
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data"
AGREGADOS_DIR = DATA_DIR / "agregados"

AGREGADOS_DIR.mkdir(
    parents=True,
    exist_ok=True
)

INPUT_CSV = DATA_DIR / "dataset_agrorisk_validado.csv"

if not INPUT_CSV.exists():
    INPUT_CSV = DATA_DIR / "dataset_agrorisk.csv"


# ============================================================
# FUNÇÃO PRINCIPAL
# ============================================================

def executar_agregacao():

    print("=" * 65)
    print(
        "  ETL [2/3] — Agregação e Consolidação "
        "Operacional (AgroRisk)"
    )
    print("=" * 65)

    if not INPUT_CSV.exists():

        print(
            f"❌ Arquivo de dados não encontrado em "
            f"{INPUT_CSV}"
        )

        return False

    df = pd.read_csv(INPUT_CSV)

    # --------------------------------------------------------
    # SCORE ANALÍTICO
    # --------------------------------------------------------
    #
    # O dataset pode não possuir score_risco calculado
    # pelo modelo ML.
    #
    # Nesse caso, é utilizado um score derivado do nível
    # de risco exclusivamente para agregação analítica.
    #
    # Esse score NÃO representa o score probabilístico
    # produzido pelo modelo de Machine Learning.
    # --------------------------------------------------------

    if "score_risco" not in df.columns:

        pesos = {
            "BAIXO": 15,
            "MEDIO": 50,
            "ALTO": 90
        }

        df["score_risco"] = (
            df["nivel_risco"]
            .astype(str)
            .str.upper()
            .map(pesos)
            .fillna(50)
        )

    # --------------------------------------------------------
    # FAIXAS DE SCORE
    # --------------------------------------------------------

    bins = [
        -1,
        30,
        70,
        100
    ]

    labels = [
        "0-30 (Baixo)",
        "31-70 (Médio)",
        "71-100 (Crítico)"
    ]

    df["faixa_score"] = pd.cut(
        df["score_risco"],
        bins=bins,
        labels=labels
    )

    # --------------------------------------------------------
    # 1. AGREGAÇÃO DETALHADA
    # --------------------------------------------------------

    agregado_detalhado = (
        df
        .groupby(
            [
                "equipamento",
                "tipo_solo",
                "faixa_score"
            ],
            observed=False
        )
        .agg(
            qtd_operacoes=("id", "count"),
            chuva_media=("chuva_72h", "mean"),
            umidade_media=("umidade_solo", "mean"),
            score_medio=("score_risco", "mean")
        )
        .reset_index()
    )

    out_detalhado = (
        AGREGADOS_DIR /
        "agregados_detalhados.csv"
    )

    agregado_detalhado.to_csv(
        out_detalhado,
        index=False,
        encoding="utf-8-sig"
    )

    # --------------------------------------------------------
    # 2. AGREGAÇÃO POR EQUIPAMENTO
    # --------------------------------------------------------

    agregado_equipamento = (
        df
        .groupby("equipamento")
        .agg(
            total_operacoes=("id", "count"),
            score_medio=("score_risco", "mean"),
            alertas_altos=(
                "nivel_risco",
                lambda x: (
                    x.astype(str).str.upper() == "ALTO"
                ).sum()
            )
        )
        .reset_index()
    )

    out_equipamento = (
        AGREGADOS_DIR /
        "agregados_por_equipamento.csv"
    )

    agregado_equipamento.to_csv(
        out_equipamento,
        index=False,
        encoding="utf-8-sig"
    )

    # --------------------------------------------------------
    # 3. AGREGAÇÃO POR TIPO DE SOLO
    # --------------------------------------------------------

    agregado_solo = (
        df
        .groupby("tipo_solo")
        .agg(
            total_operacoes=("id", "count"),
            score_medio=("score_risco", "mean"),
            alertas_altos=(
                "nivel_risco",
                lambda x: (
                    x.astype(str).str.upper() == "ALTO"
                ).sum()
            )
        )
        .reset_index()
    )

    out_solo = (
        AGREGADOS_DIR /
        "agregados_por_tipo_solo.csv"
    )

    agregado_solo.to_csv(
        out_solo,
        index=False,
        encoding="utf-8-sig"
    )

    # --------------------------------------------------------
    # 4. AGREGAÇÃO POR FAIXA DE SCORE
    # --------------------------------------------------------

    agregado_faixa = (
        df
        .groupby("faixa_score", observed=False)
        .agg(
            total_operacoes=("id", "count"),
            score_medio=("score_risco", "mean")
        )
        .reset_index()
    )

    out_faixa = (
        AGREGADOS_DIR /
        "agregados_por_faixa_score.csv"
    )

    agregado_faixa.to_csv(
        out_faixa,
        index=False,
        encoding="utf-8-sig"
    )

    # --------------------------------------------------------
    # RESULTADO
    # --------------------------------------------------------

    print("✅ Agregação concluída com sucesso!")

    print(
        f"   • Agregado detalhado: "
        f"{out_detalhado}"
    )

    print(
        f"   • Por equipamento: "
        f"{out_equipamento}"
    )

    print(
        f"   • Por tipo de solo: "
        f"{out_solo}"
    )

    print(
        f"   • Por faixa de score: "
        f"{out_faixa}"
    )

    return True


if __name__ == "__main__":
    executar_agregacao()
