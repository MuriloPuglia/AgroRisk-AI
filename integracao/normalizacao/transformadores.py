# -*- coding: utf-8 -*-
"""Transforma respostas brutas de cada fonte no contrato do modelo."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Dict, Optional


def somar_chuva_72h(hourly: Dict[str, Any]) -> Optional[float]:
    """Soma precipitação horária nas últimas 72 h (Open-Meteo)."""
    times = hourly.get("time") or []
    precs = hourly.get("precipitation") or []
    if not times or not precs:
        return None

    agora = datetime.now()
    limite = agora - timedelta(hours=72)
    total = 0.0
    usados = 0

    for marca, valor in zip(times, precs):
        if valor is None:
            continue
        try:
            dt = datetime.fromisoformat(str(marca))
        except ValueError:
            continue
        if limite <= dt <= agora + timedelta(hours=1):
            total += float(valor)
            usados += 1

    if usados == 0:
        total = sum(float(v) for v in precs[-72:] if v is not None)
    return round(total, 2)


def transformar_open_meteo(
    response: Dict[str, Any],
    latitude: float,
    longitude: float,
) -> Dict[str, Any]:
    current = response.get("current") or {}
    return {
        "temperatura": current.get("temperature_2m"),
        "umidade_relativa": current.get("relative_humidity_2m"),
        "precipitacao_atual": current.get("precipitation", 0) or 0,
        "chuva_72h": somar_chuva_72h(response.get("hourly") or {}),
        "timestamp": current.get("time"),
        "latitude": latitude,
        "longitude": longitude,
        "fonte": "open-meteo",
    }


def transformar_inmet(response: Dict[str, Any], estacao: str) -> Dict[str, Any]:
    """Mapeia um registro INMET (quando disponível) para o contrato climático."""
    temperatura = response.get("TEM_INS") or response.get("temperatura")
    chuva = response.get("CHUVA") or response.get("chuva_72h")
    return {
        "temperatura": float(temperatura) if temperatura not in (None, "") else None,
        "chuva_72h": float(chuva) if chuva not in (None, "") else None,
        "estacao": estacao,
        "fonte": "inmet",
    }
