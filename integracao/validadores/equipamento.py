# -*- coding: utf-8 -*-
"""Validadores de máquina e operação."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from integracao.contrato import (
    EQUIPAMENTOS,
    FAIXA_TREINO,
    LIMITES,
    TIPOS_PNEU,
    UNIDADES,
)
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


class ValidadorEquipamento:
    """Tipo de máquina, pneu, peso, hora e histórico de atolamentos."""

    @classmethod
    def validar(cls, dados: Dict[str, Any]) -> ResultadoValidacao:
        erros: List[str] = []
        avisos: List[str] = []

        if "equipamento" in dados and dados["equipamento"] not in EQUIPAMENTOS:
            erros.append(
                f"equipamento inválido: {dados['equipamento']!r} "
                f"(esperado: {', '.join(EQUIPAMENTOS)})"
            )
        if "tipo_pneu" in dados and dados["tipo_pneu"] not in TIPOS_PNEU:
            erros.append(
                f"tipo_pneu inválido: {dados['tipo_pneu']!r} "
                f"(esperado: {', '.join(TIPOS_PNEU)})"
            )
        if "peso_equipamento" in dados:
            _checar_faixa("peso_equipamento", dados["peso_equipamento"], erros, avisos)
        if "hora_operacao" in dados:
            _checar_faixa("hora_operacao", dados["hora_operacao"], erros, avisos)
        if "historico_atolamentos" in dados:
            _checar_faixa(
                "historico_atolamentos", dados["historico_atolamentos"], erros, avisos
            )

        return ResultadoValidacao(valido=len(erros) == 0, erros=erros, avisos=avisos)
