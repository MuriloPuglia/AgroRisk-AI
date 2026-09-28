# -*- coding: utf-8 -*-
"""
Cliente HTTP reutilizável: timeout, retry com backoff e cache em memória.
"""

from __future__ import annotations

import logging
import time
from typing import Any, Dict, Optional

try:
    import requests
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "A camada de APIs precisa do pacote requests. "
        "Instale com: pip install requests"
    ) from exc

from integracao.cache.cache_manager import CacheManager

logger = logging.getLogger("agrorisk.integracao")


class APIException(Exception):
    """Falha ao consultar uma API externa após as tentativas configuradas."""


class APIClientBase:
    """GET/POST com retry, backoff e cache TTL para respostas GET."""

    def __init__(
        self,
        base_url: str,
        timeout: tuple[int, int] = (10, 30),
        max_retries: int = 3,
        retry_delay: float = 1.0,
        cache_ttl_minutes: int = 30,
        cache: Optional[CacheManager] = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.cache = cache or CacheManager(ttl_minutes=cache_ttl_minutes)
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "AgroRisk-AI/1.0 (FIAP Challenge)",
            "Accept": "application/json",
        })

    def _montar_url(self, endpoint: str) -> str:
        if endpoint.startswith("http://") or endpoint.startswith("https://"):
            return endpoint
        return f"{self.base_url}/{endpoint.lstrip('/')}"

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict] = None,
        data: Optional[Dict] = None,
        use_cache: bool = True,
    ) -> Dict[str, Any]:
        url = self._montar_url(endpoint)
        params = params or {}
        method = method.upper()

        if not use_cache:
            self.cache.registrar_sem_cache()

        if use_cache and method == "GET":
            cached = self.cache.get(CacheManager.chave(url, params))
            if cached is not None:
                return cached

        ultimo_erro: Optional[Exception] = None
        for tentativa in range(self.max_retries):
            try:
                resposta = self.session.request(
                    method=method,
                    url=url,
                    params=params,
                    json=data,
                    timeout=self.timeout,
                )
                if 400 <= resposta.status_code < 500:
                    raise APIException(
                        f"Erro do cliente HTTP {resposta.status_code}: "
                        f"{resposta.text[:300]}"
                    )
                resposta.raise_for_status()
                resultado = resposta.json()

                if use_cache and method == "GET":
                    self.cache.set(CacheManager.chave(url, params), resultado)
                return resultado

            except APIException:
                raise
            except requests.exceptions.Timeout as err:
                ultimo_erro = err
                logger.warning(
                    "timeout %s (%s/%s)", url, tentativa + 1, self.max_retries
                )
            except (requests.exceptions.RequestException, ValueError) as err:
                ultimo_erro = err
                logger.warning(
                    "falha HTTP %s (%s/%s): %s",
                    url, tentativa + 1, self.max_retries, err,
                )

            if tentativa < self.max_retries - 1:
                time.sleep(self.retry_delay * (2 ** tentativa))

        raise APIException(
            f"Falha após {self.max_retries} tentativas em {url}: {ultimo_erro}"
        )

    def get(
        self,
        endpoint: str,
        params: Optional[Dict] = None,
        use_cache: bool = True,
    ) -> Dict[str, Any]:
        return self._request("GET", endpoint, params=params, use_cache=use_cache)

    def post(self, endpoint: str, data: Dict) -> Dict[str, Any]:
        return self._request("POST", endpoint, data=data, use_cache=False)

    def limpar_cache(self) -> None:
        self.cache.clear()
