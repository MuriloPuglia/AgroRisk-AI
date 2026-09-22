"""
Utilitários para proteção de dados sensíveis.

Responsável por:
- identificar campos sensíveis;
- mascarar dados antes de serem registrados em logs;
- evitar exposição acidental de credenciais e tokens.
"""

import re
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
    "cpf",
    "cnpj",
    "email",
}


def mascarar_valor(chave: str, valor: Any) -> str:
    """
    Mascara dados sensíveis de forma inteligente baseado no tipo de dado.

    Args:
        chave: Nome do campo (para identificar tipo de mascaramento).
        valor: Valor que pode ser sensível.

    Returns:
        Valor mascarado conforme tipo de dado.
    """

    if valor is None:
        return ""

    valor_str = str(valor)
    chave_lower = chave.lower()

    # Senhas: nunca logar nem hash
    if chave_lower in {"password", "senha", "senha_hash"}:
        return "***"

    # Tokens JWT: mostrar primeiros 6 + ... + últimos 4
    if chave_lower in {"token", "access_token", "refresh_token", "authorization"}:
        if len(valor_str) > 10:
            return f"{valor_str[:6]}...{valor_str[-4:]}"
        return "***TOKEN***"

    # CPF: 000.000.000-00
    if chave_lower == "cpf":
        # Remover caracteres não numéricos
        cpf_digitos = re.sub(r"\D", "", valor_str)
        if len(cpf_digitos) == 11:
            return f"***.{cpf_digitos[3:6]}.{cpf_digitos[6:9]}-**"
        return "***CPF***"

    # CNPJ: 00.000.000/0000-00
    if chave_lower == "cnpj":
        cnpj_digitos = re.sub(r"\D", "", valor_str)
        if len(cnpj_digitos) == 14:
            return f"**.{cnpj_digitos[2:5]}.{cnpj_digitos[5:8]}/****-**"
        return "***CNPJ***"

    # Email: r***i@domain.com
    if chave_lower == "email":
        if "@" in valor_str:
            partes = valor_str.split("@")
            if len(partes[0]) > 2:
                return f"{partes[0][0]}***{partes[0][-1]}@{partes[1]}"
            return f"***@{partes[1]}"
        return "***EMAIL***"

    # Secrets/Chaves: mostrar primeiros 4 + ...
    if chave_lower in {"secret", "secret_key", "jwt_secret_key", "oracle_password"}:
        if len(valor_str) > 4:
            return f"{valor_str[:4]}***"
        return "***SECRET***"

    # Default para outros campos sensíveis
    return "***REDACTED***"


mascarar_dado = mascarar_valor


def proteger_dados(dados: dict[str, Any]) -> dict[str, Any]:
    """
    Remove a exposição de campos sensíveis de um dicionário.

    Cria uma cópia dos dados e substitui os valores
    dos campos sensíveis por um valor mascarado inteligente.

    Args:
        dados: Dicionário contendo os dados a proteger.

    Returns:
        Cópia dos dados com campos sensíveis mascarados.
    """

    dados_protegidos = {}

    for chave, valor in dados.items():
        chave_normalizada = chave.lower()

        if chave_normalizada in CAMPOS_SENSIVEIS:
            dados_protegidos[chave] = mascarar_valor(chave, valor)
        elif isinstance(valor, dict):
            # Recursivamente proteger dicionários aninhados
            dados_protegidos[chave] = proteger_dados(valor)
        elif isinstance(valor, list):
            # Proteger listas de dicionários
            dados_protegidos[chave] = [
                proteger_dados(item) if isinstance(item, dict) else item
                for item in valor
            ]
        else:
            dados_protegidos[chave] = valor

    return dados_protegidos


def validar_input_string(
    valor: str,
    max_length: int = 1000,
    permitir_html: bool = False,
) -> tuple[bool, str]:
    """
    Valida strings de entrada contra XSS e injeção SQL.

    Args:
        valor: String a validar.
        max_length: Comprimento máximo permitido.
        permitir_html: Se True, não sanitiza HTML.

    Returns:
        Tupla (válido, valor_sanitizado ou mensagem_erro).
    """

    if not valor:
        return True, valor

    # Verificar comprimento
    if len(valor) > max_length:
        return False, f"Valor excede o tamanho máximo de {max_length} caracteres."

    # Strip de espaços em branco
    valor_sanitizado = valor.strip()

    # Sanitização contra XSS se HTML não permitido
    if not permitir_html:
        # Remover tags HTML perigosas
        xss_patterns = [
            r"<script\b[^>]*>.*?</script>",
            r"<iframe\b[^>]*>.*?</iframe>",
            r"javascript:",
            r"on\w+\s*=",
        ]

        for pattern in xss_patterns:
            if re.search(pattern, valor_sanitizado, re.IGNORECASE):
                return False, "Conteúdo potencialmente malicioso detectado."

        # Escapar caracteres HTML básicos
        valor_sanitizado = valor_sanitizado.replace("<", "&lt;").replace(">", "&gt;")

    # Verificar padrões de injeção SQL
    sql_patterns = [
        r";\s*drop\s+table",
        r";\s*delete\s+from",
        r";\s*insert\s+into",
        r";\s*update\s+.*\s+set",
        r"union\s+select",
        r"--\s*$",
        r"/\*.*\*/",
    ]

    for pattern in sql_patterns:
        if re.search(pattern, valor_sanitizado, re.IGNORECASE):
            return False, "Padrão de injeção SQL detectado."

    return True, valor_sanitizado
