# -*- coding: utf-8 -*-
"""Camada de integração de fontes do AgroRisk AI."""

from integracao.coletor import Coleta, ColetorFontes, coletar_operacao
from integracao.contrato import CIDADES_GLEBA, FEATURES, resolver_gleba
from integracao.simuladores.iot_sensores import SimuladorIoT, simular_leitura_iot
from integracao.validadores.entrada import ResultadoValidacao, validar_operacao

__all__ = [
    "CIDADES_GLEBA",
    "FEATURES",
    "Coleta",
    "ColetorFontes",
    "coletar_operacao",
    "SimuladorIoT",
    "simular_leitura_iot",
    "ResultadoValidacao",
    "validar_operacao",
]
