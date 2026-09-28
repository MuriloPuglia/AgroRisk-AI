# -*- coding: utf-8 -*-
"""Rastreabilidade das coletas da camada de integração."""

from __future__ import annotations

from typing import Any, Dict
from uuid import uuid4


def adicionar_rastreabilidade(metadata: Dict[str, Any]) -> Dict[str, Any]:
    """Adiciona um identificador único à coleta."""
    rastreado = dict(metadata)
    rastreado["coleta_id"] = str(uuid4())
    return rastreado
