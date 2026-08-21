# -*- coding: utf-8 -*-
"""Validadores de chuva e temperatura."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from integracao.contrato import FAIXA_TREINO, LIMITES, UNIDADES
from integracao.validadores.resultado import ResultadoValidacao


def _numero(valor: Any) -> Optional[float]:
    if valor is None or isinstance(valor, bool):
        return None
    try:
        return float(valor)
    except (TypeError, ValueError):
        return None


def _checar_faixa(campo: str, valor: Any, erros: List[str], avisos: List[str]) -> None:
    numero = _numero(valor)
    unidade = UNIDADES.get(campo, "")
    minimo, maximo = LIMITES[campo]
    if numero is None:
        erros.append(f"{campo} não é numérico: {valor!r}")
        return
    if not minimo <= numero <= maximo:
        erros.append(
            f"{campo} fora da faixa física: {numero} {unidade} "
            f"(esperado: {minimo:g}–{maximo:g})"
        )
        return
    treino = FAIXA_TREINO.get(campo)
    if treino and not treino[0] <= numero <= treino[1]:
        avisos.append(
            f"{campo}={numero} está fora da faixa de treino "
            f"({treino[0]:g}–{treino[1]:g} {unidade})."
        )


class ValidadorClima:
    """Regras físicas de chuva acumulada e temperatura ambiente."""

    @staticmethod
    def validar_chuva_acumulada(chuva_72h: float) -> ResultadoValidacao:
        erros: List[str] = []
        avisos: List[str] = []
        _checar_faixa("chuva_72h", chuva_72h, erros, avisos)
        if _numero(chuva_72h) is not None and chuva_72h > 120:
            avisos.append(
                f"Chuva extrema detectada ({chuva_72h} mm). "
                "Possível evento meteorológico intenso."
            )
        return ResultadoValidacao(valido=len(erros) == 0, erros=erros, avisos=avisos)

    @staticmethod
    def validar_temperatura(
        temperatura: float,
        hora: Optional[int] = None,
    ) -> ResultadoValidacao:
        erros: List[str] = []
        avisos: List[str] = []
        _checar_faixa("temperatura", temperatura, erros, avisos)
        if hora is not None and _numero(temperatura) is not None:
            if 6 <= hora <= 18 and temperatura < 15:
                avisos.append(
                    f"Temperatura baixa ({temperatura}°C) para período diurno "
                    f"({hora}h)."
                )
            if (hora < 6 or hora > 18) and temperatura > 35:
                avisos.append(
                    f"Temperatura alta ({temperatura}°C) para período noturno "
                    f"({hora}h)."
                )
        return ResultadoValidacao(valido=len(erros) == 0, erros=erros, avisos=avisos)

    @classmethod
    def validar(cls, dados: Dict[str, Any]) -> ResultadoValidacao:
        resultado = ResultadoValidacao(valido=True)
        if "chuva_72h" in dados:
            resultado = resultado.mesclar(
                cls.validar_chuva_acumulada(dados["chuva_72h"])
            )
        if "temperatura" in dados:
            hora = dados.get("hora_operacao")
            hora_int = int(hora) if _numero(hora) is not None else None
            resultado = resultado.mesclar(
                cls.validar_temperatura(dados["temperatura"], hora_int)
            )
        return resultado
