# -*- coding: utf-8 -*-
"""
Demo da camada de integração.

    python -m integracao
    python -m integracao --cenario critico
    python -m integracao --clima-real
"""

from __future__ import annotations

import argparse
import json
import logging
import sys

from integracao.coletor import ColetorFontes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Coleta dados de telemetria/ambiente e valida o payload do modelo."
    )
    parser.add_argument(
        "--cenario",
        choices=["critico", "moderado", "seguro", "aleatorio"],
        default="critico",
        help="Perfil da simulação IoT (padrão: critico).",
    )
    parser.add_argument(
        "--clima-real",
        action="store_true",
        help="Busca chuva 72h e temperatura na Open-Meteo para a cidade escolhida.",
    )
    parser.add_argument(
        "--equipamento",
        choices=["Trator", "Colheitadeira", "Pulverizador"],
        default=None,
    )
    parser.add_argument(
        "--cidade",
        default="Campinas",
        help="Cidade da gleba (geocoding Open-Meteo quando --clima-real).",
    )
    parser.add_argument(
        "--estado",
        default="SP",
        help="UF da gleba.",
    )
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    coleta = ColetorFontes().coletar(
        cenario=args.cenario,
        usar_clima_real=args.clima_real,
        equipamento=args.equipamento,
        cidade=args.cidade,
        estado=args.estado,
    )

    print("=== AgroRisk AI — coleta de fontes ===")
    print(f"cenário IoT     : {coleta.metadata['cenario']}")
    print(f"gleba           : {coleta.metadata.get('cidade_ref')}/{coleta.metadata.get('estado_ref')}")
    print(f"fonte_dados     : {coleta.metadata['fonte_dados']}")
    print(f"origem do clima : {coleta.metadata['origem_clima']}")
    print(f"validação       : {'OK' if coleta.validacao.valido else 'RECUSADO'}")
    if coleta.validacao.erros:
        print("erros:")
        for erro in coleta.validacao.erros:
            print(f"  - {erro}")
    if coleta.validacao.avisos:
        print("avisos:")
        for aviso in coleta.validacao.avisos:
            print(f"  - {aviso}")
    print("\nPayload para o backend:")
    print(json.dumps(coleta.para_backend(), indent=2, ensure_ascii=False))
    return 0 if coleta.validacao.valido else 1


if __name__ == "__main__":
    sys.exit(main())
