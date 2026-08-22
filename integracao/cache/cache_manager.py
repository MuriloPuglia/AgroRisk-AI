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
    """Dicionário com expiração. Suficiente para o demo da sprint."""

    def __init__(self, ttl_minutes: int = 30) -> None:
        self.ttl = timedelta(minutes=ttl_minutes)
        self._dados: Dict[str, tuple] = {}

    @staticmethod
    def chave(url: str, params: Optional[Dict] = None) -> str:
        payload = f"{url}:{json.dumps(params or {}, sort_keys=True, default=str)}"
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def get(self, chave: str) -> Optional[Any]:
        item = self._dados.get(chave)
        if not item:
            return None
        dado, gravado_em = item
        if datetime.now() - gravado_em >= self.ttl:
            del self._dados[chave]
            return None
        logger.debug("cache hit %s", chave[:8])
        return dado

    def set(self, chave: str, dado: Any) -> None:
        self._dados[chave] = (dado, datetime.now())

    def clear(self) -> None:
        self._dados.clear()

    def __len__(self) -> int:
        return len(self._dados)
