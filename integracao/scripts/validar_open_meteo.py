# -*- coding: utf-8 -*-

"""
Validação prática da integração com a Open-Meteo.

Executa uma coleta climática real para as 10 cidades de CIDADES_GLEBA
e gera uma evidência em CSV.

Em caso de falha da Open-Meteo, utiliza o simulador IoT como fallback.
"""

from __future__ import annotations

import csv
import time
from pathlib import Path

from integracao.apis.base_client import APIException
from integracao.apis.open_meteo import OpenMeteoClient
from integracao.contrato import CIDADES_GLEBA
from integracao.coletor import ColetorFontes


def main() -> None:
    """Executa as 10 coletas e salva a evidência em CSV."""

    cliente = OpenMeteoClient()
    coletor = ColetorFontes(clima=cliente)

    pasta_evidencias = Path("integracao/evidencias")
    pasta_evidencias.mkdir(parents=True, exist_ok=True)

    arquivo_csv = pasta_evidencias / "validacao_open_meteo.csv"

    linhas = []

    for gleba in CIDADES_GLEBA[:10]:
        cidade = gleba["cidade"]
        estado = gleba["estado"]
        latitude = float(gleba["latitude"])
        longitude = float(gleba["longitude"])

        print(f"Coletando {cidade}/{estado}...")

        inicio = time.perf_counter()

        try:
            dados = cliente.obter_dados_localizacao(
                latitude=latitude,
                longitude=longitude,
            )

            tempo_ms = round(
                (time.perf_counter() - inicio) * 1000,
                2,
            )

            linhas.append(
                {
                    "cidade": f"{cidade}/{estado}",
                    "lat": latitude,
                    "lon": longitude,
                    "status": "ok",
                    "temperatura": dados.get("temperatura"),
                    "chuva_72h": dados.get("chuva_72h"),
                    "tempo_resposta_ms": tempo_ms,
                    "origem": "open-meteo",
                }
            )

            print(
                f"  OK - {tempo_ms} ms | "
                f"temp={dados.get('temperatura')} | "
                f"chuva_72h={dados.get('chuva_72h')}"
            )

        except APIException as err:
            tempo_ms = round(
                (time.perf_counter() - inicio) * 1000,
                2,
            )

            print(f"  FALHA Open-Meteo: {err}")
            print("  Usando simulador como fallback...")

            coleta = coletor.coletar(
                cenario="aleatorio",
                usar_clima_real=False,
                latitude=latitude,
                longitude=longitude,
                cidade=cidade,
                estado=estado,
            )

            linhas.append(
                {
                    "cidade": f"{cidade}/{estado}",
                    "lat": latitude,
                    "lon": longitude,
                    "status": "fallback",
                    "temperatura": coleta.operacao.get("temperatura"),
                    "chuva_72h": coleta.operacao.get("chuva_72h"),
                    "tempo_resposta_ms": tempo_ms,
                    "origem": "fallback",
                }
            )

            print("  Fallback concluído.")

    campos = [
        "cidade",
        "lat",
        "lon",
        "status",
        "temperatura",
        "chuva_72h",
        "tempo_resposta_ms",
        "origem",
    ]

    with arquivo_csv.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as arquivo:
        writer = csv.DictWriter(
            arquivo,
            fieldnames=campos,
        )
        writer.writeheader()
        writer.writerows(linhas)

    print()
    print(f"Evidência salva em: {arquivo_csv}")
    print(f"Total de cidades: {len(linhas)}")


if __name__ == "__main__":
    main()
