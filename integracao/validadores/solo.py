# -*- coding: utf-8 -*-
"""Validadores de solo e terreno."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from integracao.contrato import FAIXA_TREINO, LIMITES, TIPOS_SOLO, UNIDADES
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


class ValidadorSolo:
    """Umidade, tipo, declividade e distância até água."""

    @staticmethod
    def validar_umidade_solo(
        umidade_solo: float,
        tipo_solo: str = "franco",
        chuva_72h: Optional[float] = None,
    ) -> ResultadoValidacao:
        erros: List[str] = []
        avisos: List[str] = []
        _checar_faixa("umidade_solo", umidade_solo, erros, avisos)

        if tipo_solo == "arenoso" and _numero(umidade_solo) is not None and umidade_solo > 70:
            avisos.append(
                f"Umidade alta ({umidade_solo}%) para solo arenoso, que drena rápido."
            )
        if (
            tipo_solo == "argiloso"
            and _numero(umidade_solo) is not None
            and chuva_72h is not None
            and umidade_solo < 20
            and chuva_72h > 50
        ):
            avisos.append(
                f"Umidade baixa ({umidade_solo}%) inconsistente com solo argiloso "
                f"e chuva recente ({chuva_72h} mm)."
            )
        if (
            chuva_72h is not None
            and _numero(umidade_solo) is not None
            and chuva_72h > 80
            and umidade_solo < 40
        ):
            avisos.append(
                f"Umidade do solo baixa ({umidade_solo}%) após chuva intensa "
                f"({chuva_72h} mm)."
            )
        return ResultadoValidacao(valido=len(erros) == 0, erros=erros, avisos=avisos)

    @classmethod
    def validar(cls, dados: Dict[str, Any]) -> ResultadoValidacao:
        erros: List[str] = []
        avisos: List[str] = []
        resultado = ResultadoValidacao(valido=True)

        if "tipo_solo" in dados and dados["tipo_solo"] not in TIPOS_SOLO:
            erros.append(
                f"tipo_solo inválido: {dados['tipo_solo']!r} "
                f"(esperado: {', '.join(TIPOS_SOLO)})"
            )

        if "umidade_solo" in dados:
            resultado = resultado.mesclar(
                cls.validar_umidade_solo(
                    dados["umidade_solo"],
                    dados.get("tipo_solo", "franco"),
                    _numero(dados.get("chuva_72h")),
                )
            )
        if "declividade" in dados:
            _checar_faixa("declividade", dados["declividade"], erros, avisos)
        if "distancia_agua" in dados:
            _checar_faixa("distancia_agua", dados["distancia_agua"], erros, avisos)

        faixa = ResultadoValidacao(valido=len(erros) == 0, erros=erros, avisos=avisos)
        return resultado.mesclar(faixa)
