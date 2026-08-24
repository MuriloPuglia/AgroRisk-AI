"""
Utilitários para proteção de dados sensíveis.

Responsável por:
- identificar campos sensíveis;
- mascarar dados antes de serem registrados em logs;
- evitar exposição acidental de credenciais e tokens.
"""

from typing import Any


CAMPOS_SENSIVEIS = {
    "password",
    "senha",
    "senha_hash",
    "token",
    "access_token",
    "refresh_token",
    "authorization",
    "secret",
    "secret_key",
    "jwt_secret_key",
    "oracle_password",
}


def mascarar_valor(valor: Any) -> str:
    """
    Mascara completamente um valor sensível.

    Args:
        valor: Valor que não deve ser exposto.

    Returns:
        Valor mascarado.
    """

    if valor is None:
        return ""

    return "***REDACTED***"


mascarar_dado = mascarar_valor


def proteger_dados(dados: dict[str, Any]) -> dict[str, Any]:
    """
    Remove a exposição de campos sensíveis de um dicionário.

    Cria uma cópia dos dados e substitui os valores
    dos campos sensíveis por um valor mascarado.

    Args:
        dados: Dicionário contendo os dados a proteger.

    Returns:
        Cópia dos dados com campos sensíveis mascarados.
    """

    dados_protegidos = {}

    for chave, valor in dados.items():
        chave_normalizada = chave.lower()

        if chave_normalizada in CAMPOS_SENSIVEIS:
            dados_protegidos[chave] = mascarar_valor(valor)
        else:
            dados_protegidos[chave] = valor

    return dados_protegidos
