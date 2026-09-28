# -*- coding: utf-8 -*-
"""
Validação da entrada *antes* de persistir ou chamar o modelo.

Consolida clima, solo e equipamento. Complementa o ETL de banco
(`data/pipeline/etl_validacao.py`): aqui o dado ainda não entrou no Oracle.
"""

from __future__ import annotations

from typing import Any, Dict

from integracao.contrato import FEATURES, FONTES
from integracao.validadores.clima import ValidadorClima
from integracao.validadores.equipamento import ValidadorEquipamento
from integracao.validadores.resultado import ResultadoValidacao
from integracao.validadores.solo import ValidadorSolo


def validar_operacao(dados: Dict[str, Any]) -> ResultadoValidacao:
    """Valida o payload completo no contrato do modelo."""
    faltando = [campo for campo in FEATURES if campo not in dados]
    if faltando:
        return ResultadoValidacao(
            valido=False,
            erros=[f"Campos obrigatórios ausentes: {', '.join(faltando)}"],
        )

    resultado = ResultadoValidacao(valido=True)
    if "fonte_dados" in dados and dados["fonte_dados"] not in FONTES:
        resultado = resultado.mesclar(
            ResultadoValidacao(
                valido=False,
                erros=[
                    f"fonte_dados inválido: {dados['fonte_dados']!r} "
                    f"(esperado: {', '.join(FONTES)})"
                ],
            )
        )

    resultado = resultado.mesclar(ValidadorClima.validar(dados))
    resultado = resultado.mesclar(ValidadorSolo.validar(dados))
    resultado = resultado.mesclar(ValidadorEquipamento.validar(dados))

    if dados["chuva_72h"] > 80 and dados["distancia_agua"] < 100:
        resultado.avisos.append("alto risco esperado")

    if dados["tipo_solo"] == "arenoso" and dados["umidade_solo"] > 80:
        resultado.avisos.append("dado suspeito")
        
    return resultado
