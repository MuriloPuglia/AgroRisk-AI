# -*- coding: utf-8 -*-
"""
Cliente Open-Meteo — clima real sem chave de API.

Docs: https://open-meteo.com/en/docs

O que este cliente entrega para o AgroRisk:
  - temperatura atual (°C)
  - chuva acumulada nas últimas 72h (mm)

O que ele NÃO entrega:
  - umidade_solo no sentido do modelo (0–100% agronômico).
    A Open-Meteo expõe umidade volumétrica em m³/m³, unidade diferente
    da usada no treino. Umidade do solo continua vindo do sensor IoT.
"""

from __future__ import annotations

from typing import Dict, Optional, Tuple

from integracao.config import carregar_fontes
from integracao.normalizacao.transformadores import somar_chuva_72h, transformar_open_meteo

from .base_client import APIClientBase, APIException

import time

# UFs mais comuns em operação agrícola → admin1 retornado pelo geocoding
_UF_ADMIN1 = {
    "SP": "São Paulo",
    "MG": "Minas Gerais",
    "PR": "Paraná",
    "RS": "Rio Grande do Sul",
    "GO": "Goiás",
    "MT": "Mato Grosso",
    "MS": "Mato Grosso do Sul",
    "BA": "Bahia",
    "SC": "Santa Catarina",
    "TO": "Tocantins",
    "PI": "Piauí",
    "MA": "Maranhão",
}


class OpenMeteoClient(APIClientBase):
    """Forecast + geocoding da Open-Meteo."""

    def __init__(self) -> None:
        cfg = carregar_fontes().get("open_meteo", {})
        super().__init__(
            base_url=str(cfg.get("base_url", "https://api.open-meteo.com/v1")),
            timeout=(10, 30),
            max_retries=int(cfg.get("max_retries", 3)),
            retry_delay=1.0,
            cache_ttl_minutes=int(cfg.get("cache_ttl_minutes", 30)),
        )
        self._geocoding = APIClientBase(
            base_url=str(cfg.get("geocoding_url", "https://geocoding-api.open-meteo.com/v1")),
            timeout=(10, 30),
            max_retries=int(cfg.get("max_retries", 3)),
            cache_ttl_minutes=24 * 60,
        )
      
    def health_check(self) -> Dict:
        """Verifica a conectividade com a Open-Meteo e mede a latência."""
        inicio = time.perf_counter()

        try:
          self.get(
              "forecast",
              params={
                  "latitude": 0,
                  "longitude": 0,
                  "current": "temperature_2m",
                  "timezone": "UTC",
              },
              use_cache=False,
          )

          latencia_ms = round((time.perf_counter() - inicio) * 1000, 2)

          return {
            "status": "ok",
            "latencia_ms": latencia_ms,
          }

        except Exception as err:
            latencia_ms = round((time.perf_counter() - inicio) * 1000, 2)

            return {
              "status": "erro",
              "latencia_ms": latencia_ms,
              "erro": str(err),
            }

  

    def obter_dados_localizacao(
        self,
        latitude: float,
        longitude: float,
    ) -> Dict:
        if not -90 <= latitude <= 90:
            raise ValueError(f"Latitude inválida: {latitude}")
        if not -180 <= longitude <= 180:
            raise ValueError(f"Longitude inválida: {longitude}")

        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,precipitation",
            "hourly": "precipitation",
            "past_days": 3,
            "forecast_days": 1,
            "timezone": "America/Sao_Paulo",
        }

        try:
            bruto = self.get("forecast", params=params)
            self._validar_resposta(bruto)
        except APIException as err:
            raise APIException(f"Erro ao obter dados climáticos: {err}") from err

        return self._normalizar_resposta(bruto, latitude, longitude)

    def obter_coordenadas_cidade(
        self,
        cidade: str,
        estado: str,
    ) -> Tuple[float, float]:
        """Resolve cidade/UF brasileira em (latitude, longitude)."""
        params = {
            "name": cidade,
            "count": 5,
            "language": "pt",
            "format": "json",
            "country": "BR",
        }
        try:
            resposta = self._geocoding.get("search", params=params)
        except APIException as err:
            raise APIException(f"Erro no geocoding: {err}") from err

        resultados = resposta.get("results") or []
        if not resultados:
            raise APIException(f"Cidade não encontrada: {cidade}/{estado}")

        alvo = _UF_ADMIN1.get(estado.upper())
        escolhido = resultados[0]
        if alvo:
            for item in resultados:
                admin1 = (item.get("admin1") or "")
                if alvo.lower() in admin1.lower():
                    escolhido = item
                    break

        return float(escolhido["latitude"]), float(escolhido["longitude"])


    def _validar_resposta(self, response: Dict) -> None:
        """Valida os campos essenciais retornados pela Open-Meteo."""
        current = response.get("current")

        if not isinstance(current, dict):
            raise APIException("Resposta Open-Meteo sem o campo 'current'.")

        campos_current = [
            "temperature_2m",
            "relative_humidity_2m",
            "precipitation",
            "time",
        ]

        campos_faltantes = [
            campo for campo in campos_current
            if campo not in current
        ]

        hourly = response.get("hourly")

        if not isinstance(hourly, dict):
            campos_faltantes.append("hourly")
        elif "precipitation" not in hourly:
            campos_faltantes.append("hourly.precipitation")

        if campos_faltantes:
            raise APIException(
                "Resposta Open-Meteo incompleta. "
                f"Campos ausentes: {', '.join(campos_faltantes)}"
            )
  
    
    def _normalizar_resposta(
        self,
        response: Dict,
        latitude: float,
        longitude: float,
    ) -> Dict:
        return transformar_open_meteo(response, latitude, longitude)

    @staticmethod
    def _somar_chuva_72h(hourly: Dict) -> Optional[float]:
        return somar_chuva_72h(hourly)
