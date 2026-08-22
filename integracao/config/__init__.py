# -*- coding: utf-8 -*-
"""Leitura da configuração de fontes (`fontes.yaml`)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

_ARQUIVO = Path(__file__).with_name("fontes.yaml")


def _interpretar(valor: str) -> Any:
    baixo = valor.lower()
    if baixo in ("true", "yes"):
        return True
    if baixo in ("false", "no"):
        return False
    try:
        if "." in valor:
            return float(valor)
        return int(valor)
    except ValueError:
        return valor


def _ler_yaml_simples(texto: str) -> Dict[str, Any]:
    """Parser mínimo (seções de 1 nível). Evita dependência de PyYAML."""
    raiz: Dict[str, Any] = {}
    secao: str | None = None
    for bruta in texto.splitlines():
        linha = bruta.split("#", 1)[0].rstrip()
        if not linha.strip():
            continue
        if not bruta.startswith(" ") and linha.endswith(":"):
            secao = linha[:-1].strip()
            raiz[secao] = {}
            continue
        if secao is None or ":" not in linha:
            continue
        chave, _, valor = linha.strip().partition(":")
        raiz[secao][chave.strip()] = _interpretar(valor.strip())
    return raiz


def carregar_fontes(caminho: Path | None = None) -> Dict[str, Any]:
    arquivo = caminho or _ARQUIVO
    return _ler_yaml_simples(arquivo.read_text(encoding="utf-8"))
