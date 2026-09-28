# -*- coding: utf-8 -*-

"""
Teste de confiabilidade da coleta.

Executa 100 coletas:
- 50 com clima simulado
- 50 com clima real (Open-Meteo)

Valida:
- presença das 11 features
- limites físicos
- timestamp válido
- metadata.origem_clima
- resultado da validação

Ao final, apresenta a taxa de sucesso.
"""

from __future__ import annotations

from datetime import datetime

from integracao.contrato import FEATURES, LIMITES
from integracao.coletor import ColetorFontes


def validar_coleta(coleta, origem_esperada: str) -> list[str]:
    """Retorna os problemas encontrados em uma coleta."""
    erros = []

    # 1. As 11 features precisam existir
    for feature in FEATURES:
        if feature not in coleta.operacao:
            erros.append(f"feature ausente: {feature}")

    # 2. A coleta precisa passar pela validação existente
    if not coleta.validacao.valido:
        erros.append("coleta reprovada pelo validador")

    # 3. Validar origem do clima
    origem_clima = coleta.metadata.get("origem_clima")

    if origem_esperada == "simulado":
        if origem_clima != "simulador":
            erros.append(
                f"origem_clima inesperada: {origem_clima}"
            )

    elif origem_esperada == "real":
        if origem_clima not in ("open-meteo", "simulador_fallback"):
            erros.append(
                f"origem_clima inesperada: {origem_clima}"
            )

    # 4. Timestamp precisa ser válido
    timestamp = coleta.metadata.get("timestamp")

    if not timestamp:
        erros.append("timestamp ausente")
    else:
        try:
            datetime.strptime(timestamp, "%d/%m/%Y %H:%M:%S")
        except (ValueError, TypeError):
            erros.append(f"timestamp inválido: {timestamp}")

    # 5. Validar limites físicos definidos no contrato
    for campo, limites in LIMITES.items():
        if campo not in coleta.operacao:
            continue

        valor = coleta.operacao[campo]

        if not isinstance(valor, (int, float)):
            continue

        minimo, maximo = limites

        if valor < minimo or valor > maximo:
            erros.append(
                f"{campo} fora dos limites: "
                f"{valor} (esperado {minimo}..{maximo})"
            )

    return erros


def main() -> None:
    """Executa as 100 coletas e apresenta o relatório."""
    coletor = ColetorFontes()

    total = 100
    sucesso = 0
    falhas = []

    for numero in range(1, total + 1):
        usar_clima_real = numero > 50

        origem = "real" if usar_clima_real else "simulado"

        print(
            f"[{numero:03d}/{total}] "
            f"coleta {origem}...",
            end=" ",
        )

        try:
            coleta = coletor.coletar(
                cenario="aleatorio",
                usar_clima_real=usar_clima_real,
            )

            erros = validar_coleta(
                coleta,
                origem_esperada=origem,
            )

            if erros:
                falhas.append(
                    {
                        "numero": numero,
                        "origem": origem,
                        "erros": erros,
                    }
                )
                print("FALHA")
            else:
                sucesso += 1
                print("OK")

        except Exception as exc:
            falhas.append(
                {
                    "numero": numero,
                    "origem": origem,
                    "erros": [f"exceção: {exc}"],
                }
            )
            print(f"FALHA - {exc}")

    taxa = (sucesso / total) * 100

    print()
    print("=" * 60)
    print("RELATÓRIO DE CONFIABILIDADE")
    print("=" * 60)
    print(f"Total de coletas: {total}")
    print(f"Sucessos:          {sucesso}")
    print(f"Falhas:            {len(falhas)}")
    print(f"Taxa de sucesso:   {taxa:.2f}%")
    print(f"Meta do Sprint:     >= 99%")
    print("=" * 60)

    if falhas:
        print()
        print("FALHAS ENCONTRADAS:")
        for falha in falhas:
            print(
                f"- Coleta {falha['numero']} "
                f"({falha['origem']}):"
            )
            for erro in falha["erros"]:
                print(f"    • {erro}")


if __name__ == "__main__":
    main()
