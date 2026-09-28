# -*- coding: utf-8 -*-
"""
Unifica as fontes de entrada em um único payload para o backend/modelo.

Fluxo:
  cadastro da operação  +  sensores IoT (simulados)
                         +  clima Open-Meteo (opcional, com fallback)
                         →  validação
                         →  11 features + fonte_dados
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, Optional

from integracao.apis.base_client import APIException
from integracao.apis.open_meteo import OpenMeteoClient
from integracao.contrato import CIDADES_GLEBA, COORDENADAS_PADRAO, extrair_features
from integracao.normalizacao.unificador import unificar
from integracao.simuladores.iot_sensores import SimuladorIoT
from integracao.validadores.entrada import ResultadoValidacao, validar_operacao
from integracao.validadores.rastreabilidade import adicionar_rastreabilidade


@dataclass
class Coleta:
    """Resultado de uma coleta: operação pronta + rastreio da origem."""

    operacao: Dict[str, Any]
    metadata: Dict[str, Any] = field(default_factory=dict)
    validacao: ResultadoValidacao = field(
        default_factory=lambda: ResultadoValidacao(valido=True)
    )

    def para_backend(self) -> Dict[str, Any]:
        """JSON no formato esperado pelo POST /api/v1/previsao."""
        payload = dict(self.operacao)
        payload["fonte_dados"] = self.metadata.get("fonte_dados", "IOT")
        return payload

    def para_dict(self) -> Dict[str, Any]:
        return {
            "operacao": dict(self.operacao),
            "metadata": dict(self.metadata),
            "validacao": self.validacao.para_dict(),
        }


class ColetorFontes:
    """Ponto único de entrada da camada de integração."""

    def __init__(
        self,
        simulador: Optional[SimuladorIoT] = None,
        clima: Optional[OpenMeteoClient] = None,
    ) -> None:
        self.simulador = simulador or SimuladorIoT()
        self.clima = clima or OpenMeteoClient()

    def coletar(
        self,
        cenario: str = "aleatorio",
        usar_clima_real: bool = False,
        latitude: float = COORDENADAS_PADRAO["latitude"],
        longitude: float = COORDENADAS_PADRAO["longitude"],
        cadastro: Optional[Dict[str, Any]] = None,
        equipamento: Optional[str] = None,
        cidade: Optional[str] = None,
        estado: Optional[str] = None,
    ) -> Coleta:
        """
        Monta uma operação agrícola a partir das fontes disponíveis.

        Args:
            cenario: critico | moderado | seguro | aleatorio
            usar_clima_real: se True, chuva_72h e temperatura vêm da Open-Meteo
            latitude / longitude: gleba alvo (também usadas no GPS simulado)
            cadastro: sobrescreve campos (tipo_solo, historico, etc.)
            equipamento: força o tipo de máquina na simulação
            cidade / estado: se informados com clima real, geocodifica na Open-Meteo
        """
        cidade = cidade or COORDENADAS_PADRAO["cidade"]
        estado = estado or COORDENADAS_PADRAO["estado"]
        origem_geo = "catalogo"
        for item in CIDADES_GLEBA:
            if item["cidade"].lower() == cidade.lower() and item["estado"].upper() == estado.upper():
                latitude = item["latitude"]
                longitude = item["longitude"]
                break

        if usar_clima_real:
            try:
                geo = self.clima.obter_coordenadas_cidade(cidade, estado)
                latitude, longitude = float(geo[0]), float(geo[1])
                origem_geo = "geocoding"
            except (APIException, ValueError, TypeError, IndexError, KeyError):
                origem_geo = "catalogo"
        bruto = self.simulador.simular_cenario_completo(
            cenario=cenario,  # type: ignore[arg-type]
            latitude=latitude,
            longitude=longitude,
            equipamento=equipamento,
        )

        origem_clima = "simulador"
        aviso_fallback = None
        fonte_dados = "IOT"
        clima_norm = None

        if usar_clima_real:
            try:
                clima_norm = self.clima.obter_dados_localizacao(latitude, longitude)
                origem_clima = "open-meteo"
                fonte_dados = "API"
            except APIException as err:
                aviso_fallback = f"Open-Meteo indisponível, usando simulador ({err})"
                origem_clima = "simulador_fallback"

        bruto = unificar(iot=bruto, clima=clima_norm, cadastro=cadastro)
        bruto["fonte_dados"] = fonte_dados
        validacao = validar_operacao(bruto)
        if aviso_fallback:
            validacao.avisos.append(aviso_fallback)

        metadata = {
            "fonte_dados": fonte_dados,
            "origem_clima": origem_clima,
            "cenario": bruto.get("cenario", cenario),
            "timestamp": bruto.get("timestamp") or datetime.now().isoformat(),
            "latitude": bruto.get("latitude", latitude),
            "longitude": bruto.get("longitude", longitude),
            "cidade_ref": cidade,
            "estado_ref": estado,
            "origem_geo": origem_geo,
            "timestamp_clima": (clima_norm or {}).get("timestamp"),
            "umidade_relativa": (clima_norm or {}).get("umidade_relativa"),
        }

        metadata = adicionar_rastreabilidade(metadata)

        return Coleta(
            operacao=extrair_features(bruto),
            metadata=metadata,
            validacao=validacao,
        )


def coletar_operacao(**kwargs: Any) -> Coleta:
    """Atalho funcional para scripts e o dashboard."""
    return ColetorFontes().coletar(**kwargs)
