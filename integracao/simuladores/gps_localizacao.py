# -*- coding: utf-8 -*-
"""Simulador de GPS de gleba (ruído de ~5 m, típico de receptor agrícola)."""

from __future__ import annotations

import random
from typing import Dict, Optional


class SimuladorGPS:
    def __init__(self, seed: Optional[int] = None) -> None:
        if seed is not None:
            random.seed(seed)

    def ler(
        self,
        lat_base: float,
        lon_base: float,
        distancia_agua_m: float,
    ) -> Dict:
        return {
            "latitude": round(lat_base + random.uniform(-0.00005, 0.00005), 6),
            "longitude": round(lon_base + random.uniform(-0.00005, 0.00005), 6),
            "distancia_agua": round(max(1.0, distancia_agua_m + random.uniform(-10, 10)), 1),
            "precisao_m": round(random.uniform(3.0, 5.0), 1),
            "satelites": random.randint(8, 12),
        }
