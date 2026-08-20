# -*- coding: utf-8 -*-
"""
Cliente INMET (opcional).

A API pública (`apitempo.inmet.gov.br`) é instável, exige código de estação
e não devolve chuva 72h no formato do modelo. Por isso o MVP usa Open-Meteo
como fonte climática. Este cliente existe para a estrutura da sprint e
pode ser ligado em `config/fontes.yaml` (`inmet.habilitado: true`).
"""

from __future__ import annotations

from typing import Dict, Optional

from integracao.apis.base_client import APIClientBase, APIException
from integracao.config import carregar_fontes
from integracao.normalizacao.transformadores import transformar_inmet

# Estações automáticas próximas de regiões agrícolas usadas no demo
ESTACOES = {
    "Campinas": "A101",
    "Ribeirao Preto": "A714",
    "Londrina": "A869",
}


class InmetClient(APIClientBase):
    """Consulta pontual a uma estação INMET, se habilitada na config."""

    def __init__(self) -> None:
        cfg = carregar_fontes().get("inmet", {})
        super().__init__(
            base_url=str(cfg.get("base_url", "https://apitempo.inmet.gov.br")),
            timeout=int(cfg.get("timeout", 15)),
            max_retries=int(cfg.get("max_retries", 2)),
            cache_ttl_minutes=int(cfg.get("cache_ttl_minutes", 60)),
        )
        self.habilitado = bool(cfg.get("habilitado", False))

    def obter_dados_estacao(self, codigo: str, data_iso: str) -> Dict:
        if not self.habilitado:
            raise APIException(
                "INMET desabilitado em config/fontes.yaml. "
                "Use Open-Meteo como fonte climática do MVP."
            )
        try:
            bruto = self.get(f"estacao/{data_iso}/{codigo}")
        except APIException as err:
            raise APIException(f"Erro ao consultar INMET ({codigo}): {err}") from err

        registro = bruto[-1] if isinstance(bruto, list) and bruto else bruto
        if not isinstance(registro, dict):
            raise APIException("Resposta INMET sem registro utilizável.")
        return transformar_inmet(registro, codigo)

    def obter_dados_localizacao(
        self,
        latitude: float,
        longitude: float,
        cidade: str = "Campinas",
        data_iso: Optional[str] = None,
    ) -> Dict:
        from datetime import datetime

        codigo = ESTACOES.get(cidade, ESTACOES["Campinas"])
        data_iso = data_iso or datetime.now().strftime("%Y-%m-%d")
        dados = self.obter_dados_estacao(codigo, data_iso)
        dados["latitude"] = latitude
        dados["longitude"] = longitude
        return dados
