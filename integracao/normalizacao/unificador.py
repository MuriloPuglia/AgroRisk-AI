# -*- coding: utf-8 -*-
"""Une IoT, clima e cadastro em um único dict no contrato das 11 features."""

from __future__ import annotations

from typing import Any, Dict, Optional

from integracao.contrato import extrair_features


def unificar(
    iot: Dict[str, Any],
    clima: Optional[Dict[str, Any]] = None,
    cadastro: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Precedência: cadastro > clima > IoT.

    Clima só sobrescreve `chuva_72h` e `temperatura` — nunca `umidade_solo`,
    que no treino é percentual agronômico medido por sensor.
    """
    bruto = dict(iot)
    if clima:
        if clima.get("chuva_72h") is not None:
            bruto["chuva_72h"] = clima["chuva_72h"]
        if clima.get("temperatura") is not None:
            bruto["temperatura"] = clima["temperatura"]
        if clima.get("umidade_relativa") is not None:
            bruto["umidade_relativa"] = clima["umidade_relativa"]
        bruto["fonte_clima"] = clima.get("fonte")
    if cadastro:
        bruto.update(cadastro)
    bruto.update(extrair_features(bruto))
    return bruto
