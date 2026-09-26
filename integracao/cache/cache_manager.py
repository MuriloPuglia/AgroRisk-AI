# -*- coding: utf-8 -*-
"""Cache em memória com TTL — usado pelos clientes de API."""

from __future__ import annotations

import hashlib
import json
import logging
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

logger = logging.getLogger("agrorisk.integracao")


class CacheManager:
    """Dicionário com expiração e métricas de utilização."""

    def __init__(self, ttl_minutes: int = 30) -> None:
        self.ttl = timedelta(minutes=ttl_minutes)
        self._dados: Dict[str, tuple] = {}

        self.hits = 0
        self.misses = 0
        self.entradas_no_cache = 0

    @staticmethod
    def chave(url: str, params: Optional[Dict] = None) -> str:
        payload = f"{url}:{json.dumps(params or {}, sort_keys=True, default=str)}"
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def get(self, chave: str) -> Optional[Any]:
        item = self._dados.get(chave)

        if not item:
            self.misses += 1
            return None

        dado, gravado_em = item

        if datetime.now() - gravado_em >= self.ttl:
            del self._dados[chave]
            self.misses += 1
            return None

        self.hits += 1
        logger.debug("cache hit %s", chave[:8])
        return dado

    def set(self, chave: str, dado: Any) -> None:
        self._dados[chave] = (dado, datetime.now())

    def registrar_sem_cache(self) -> None:
        """Registra uma requisição que não utilizou o cache."""
        self.entradas_no_cache += 1

    def limpar_cache(self) -> None:
        """Remove todas as entradas armazenadas no cache."""
        self._dados.clear()

    def clear(self) -> None:
        """Compatibilidade com chamadas antigas."""
        self.limpar_cache()

    def metricas(self) -> Dict[str, int]:
        """Retorna métricas de utilização do cache."""
        return {
            "hits": self.hits,
            "misses": self.misses,
            "entradas_no_cache": self.entradas_no_cache,
        }

    def __len__(self) -> int:
        return len(self._dados)
