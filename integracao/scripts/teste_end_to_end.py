# -*- coding: utf-8 -*-

"""
Teste ponta a ponta da integração.

Fluxo:
    ColetorFontes.coletar()
        -> validar_operacao()
        -> para_backend()
        -> POST /risco
        -> resposta

Executa o fluxo 5 vezes e registra os resultados.
"""

from __future__ import annotations

import requests

from integracao.coletor import ColetorFontes


BASE_URL = "http://localhost:8000"


def obter_token() -> str:
    """Realiza login e retorna o token JWT."""
    resposta = requests.post(
        f"{BASE_URL}/api/v1/auth/login",
        json={
            "login": "admin",
            "senha": "Admin123#",
        },
        timeout=10,
    )

    resposta.raise_for_status()

    dados = resposta.json()
    return dados["access_token"]


def executar_e2e(token: str, numero: int) -> bool:
    """Executa uma coleta e envia para o endpoint /risco."""

    coletor = ColetorFontes()

    coleta = coletor.coletar(
        cenario="aleatorio",
        usar_clima_real=False,
    )

    print(f"\n--- E2E {numero}/5 ---")

    # 1. Validar coleta
    if not coleta.validacao.valido:
        print("FALHA: coleta reprovada na validação")
        print(coleta.validacao.para_dict())
        return False

    print("1. Coleta e validação: OK")

    # 2. Gerar payload para o backend
    payload = coleta.para_backend()

    print("2. para_backend(): OK")

    # 3. Enviar para /risco
    resposta = requests.post(
        f"{BASE_URL}/risco",
        json=payload,
        headers={
            "Authorization": f"Bearer {token}",
        },
        timeout=30,
    )

    print(f"3. POST /risco: HTTP {resposta.status_code}")

    if resposta.status_code != 200:
        print(f"Resposta: {resposta.text}")
        return False

    dados = resposta.json()

    if not dados.get("success"):
        print("FALHA: API retornou success diferente de True")
        print(dados)
        return False

    print("4. Resposta da API: OK")
    print(f"   operação: {dados.get('operacao_id')}")
    print(f"   previsão: {dados.get('previsao')}")

    return True


def main() -> None:
    """Executa as 5 rodadas do teste E2E."""

    print("=" * 60)
    print("TESTE END-TO-END — AGRO RISK AI")
    print("=" * 60)

    try:
        token = obter_token()
        print("Login: OK")
    except Exception as erro:
        print(f"Falha no login: {erro}")
        return

    sucessos = 0

    for numero in range(1, 6):
        try:
            if executar_e2e(token, numero):
                sucessos += 1
        except Exception as erro:
            print(f"FALHA inesperada na execução {numero}: {erro}")

    print()
    print("=" * 60)
    print("RESULTADO FINAL")
    print("=" * 60)
    print(f"Execuções: {5}")
    print(f"Sucessos:   {sucessos}")
    print(f"Falhas:     {5 - sucessos}")
    print("=" * 60)


if __name__ == "__main__":
    main()
