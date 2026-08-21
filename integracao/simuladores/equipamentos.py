# -*- coding: utf-8 -*-
"""Telemetria embarcada: peso e tipo de pneu por equipamento."""

from __future__ import annotations

import random
from typing import Dict, Optional

from integracao.contrato import EQUIPAMENTOS


class SimuladorEquipamento:
    def __init__(self, seed: Optional[int] = None) -> None:
        if seed is not None:
            random.seed(seed)

    def ler_telemetria(self, equipamento: str) -> Dict:
        if equipamento not in EQUIPAMENTOS:
            raise ValueError(f"Equipamento inválido: {equipamento}")

        pesos = {
            "Trator": random.randint(7000, 11000),
            "Colheitadeira": random.randint(10000, 14900),
            "Pulverizador": random.randint(5000, 9000),
        }
        pneus = {
            "Trator": ["padrao", "esteira"],
            "Colheitadeira": ["padrao", "alta_flutuacao"],
            "Pulverizador": ["padrao", "alta_flutuacao"],
        }
        return {
            "equipamento": equipamento,
            "peso_equipamento": pesos[equipamento],
            "tipo_pneu": random.choice(pneus[equipamento]),
        }
