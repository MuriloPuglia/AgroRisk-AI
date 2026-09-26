# -*- coding: utf-8 -*-
"""
Simulador de sensores IoT, GPS e telemetria da máquina.

Gera um payload *plano* no contrato do modelo (as 11 features).
Os cenários (critico / moderado / seguro) seguem a mesma lógica
do gerador de dataset, para o demo produzir scores coerentes.
"""

from __future__ import annotations

import math
import random
from datetime import datetime
from typing import Dict, Literal, Optional

from integracao.contrato import COORDENADAS_PADRAO, EQUIPAMENTOS, TIPOS_SOLO
from integracao.simuladores.equipamentos import SimuladorEquipamento
from integracao.simuladores.gps_localizacao import SimuladorGPS

Cenario = Literal[
    "critico",
    "moderado",
    "seguro",
    "aleatorio",
    "borda",
]

class SimuladorIoT:
    """Rede fictícia de sensores de gleba + telemetria embarcada."""

    def __init__(self, seed: Optional[int] = None) -> None:
        if seed is not None:
            random.seed(seed)
        self.gps = SimuladorGPS(seed=seed)
        self.equipamentos = SimuladorEquipamento(seed=seed)

    def ler_sensor_umidade(
        self,
        tipo_solo: str,
        chuva_recente_mm: float = 0.0,
    ) -> float:
        """Simula umidade do solo usando distribuição Beta."""

        faixas = {
            "argiloso": (40.0, 80.0),
            "franco": (30.0, 65.0),
            "arenoso": (10.0, 50.0),
        }

        parametros = {
            "argiloso": (5.0, 3.0),
            "franco": (4.0, 4.0),
            "arenoso": (2.0, 5.0),
        }

        minimo, maximo = faixas.get(tipo_solo, faixas["franco"])
        alpha, beta = parametros.get(tipo_solo, parametros["franco"])
    
        # Gera valor entre 0 e 1 usando distribuição Beta.
        amostra = random.betavariate(alpha, beta)
    
        # Converte para a faixa característica do tipo de solo.
        umidade = minimo + amostra * (maximo - minimo)
    
        # Chuva recente aumenta a umidade simulada.
        if chuva_recente_mm > 0:
            umidade += min(chuva_recente_mm * 0.5, 30.0)
    
        # Pequeno ruído do sensor.
        umidade += random.uniform(-2.0, 2.0)
    
        return round(max(0.0, min(100.0, umidade)), 1)

    def ler_sensor_temperatura(
        self,
        hora_do_dia: int,
        estacao: str = "verao",
    ) -> float:
        base = {"verao": 32, "outono": 26, "inverno": 22, "primavera": 28}.get(estacao, 32)
        angulo = ((hora_do_dia - 5) / 24.0) * 2 * math.pi
        temperatura = base + 6 * math.sin(angulo) + random.uniform(-0.5, 0.5)
        return round(temperatura, 1)

    def ler_sensor_solar(self, hora_do_dia: int) -> float:
        """Simula irradiância solar em W/m²."""
        hora = max(0, min(23, hora_do_dia))

        if hora < 6 or hora >= 18:
            return 0.0

        angulo = ((hora - 6) / 12.0) * math.pi
        irradiancia = 1000.0 * math.sin(angulo)
        irradiancia += random.uniform(-30.0, 30.0)

        return round(max(0.0, irradiancia), 1)

    def ler_sensor_declividade(self, declividade_real: float) -> float:
        """Simula declividade com distribuição Weibull."""

        # Gera uma amostra Weibull com maior concentração em valores baixos.
        amostra = random.weibullvariate(4.0, 1.5)

        # Combina a característica do terreno com a distribuição do sensor.
        leitura = (declividade_real * 0.5) + (amostra * 0.5)

        # Ruído pequeno de medição.
        leitura += random.uniform(-0.5, 0.5)

        return round(min(20.0, max(0.0, leitura)), 1)

    def ler_gps(
        self,
        lat_base: float,
        lon_base: float,
        distancia_agua_m: float,
    ) -> Dict:
        return self.gps.ler(lat_base, lon_base, distancia_agua_m)

    def _telemetria(self, equipamento: str) -> Dict:
        return self.equipamentos.ler_telemetria(equipamento)

    def _gerar_chuva(self, cenario: Cenario) -> float:
        """Gera chuva usando distribuição Gamma parametrizada por cenário."""

        faixas = {
            "critico": (80.0, 100.0),
            "moderado": (40.0, 75.0),
            "seguro": (0.0, 35.0),
            "aleatorio": (0.0, 100.0),
        }

        alpha, escala = {
            "critico": (9.0, 1.0),
            "moderado": (5.0, 1.0),
            "seguro": (2.0, 1.0),
            "aleatorio": (4.0, 1.0),
        }[cenario]

        amostra = random.gammavariate(alpha, escala)

        minimo, maximo = faixas[cenario]

        # Normaliza a amostra Gamma para a faixa do cenário.
        valor = amostra / (amostra + 10.0)
        chuva = minimo + valor * (maximo - minimo)

        return round(min(100.0, max(0.0, chuva)), 1)

    def _parametros_cenario(self, cenario: Cenario) -> Dict:
        if cenario == "borda":
            return {
                "tipo_solo": "franco",
                "chuva_72h": 70.0,
                "declividade": 10.0,
                "distancia_agua": 98.0,
                "precisao_m": 4.0,
                "hora": 12,
                "historico": 3,
            }
        if cenario == "critico":
            return {
                "tipo_solo": "argiloso",
                "chuva_72h": self._gerar_chuva("critico"),
                "declividade": random.uniform(12, 20),
                "distancia_agua": random.uniform(20, 80),
                "hora": random.randint(13, 16),
                "historico": random.randint(2, 6),
            }
        if cenario == "moderado":
            return {
                "tipo_solo": random.choice(["argiloso", "franco"]),
                "chuva_72h": self._gerar_chuva("moderado"),
                "declividade": random.uniform(5, 12),
                "distancia_agua": random.uniform(100, 350),
                "hora": random.randint(10, 15),
                "historico": random.randint(1, 4),
            }
        if cenario == "seguro":
            return {
                "tipo_solo": random.choice(["franco", "arenoso"]),
                "chuva_72h": self._gerar_chuva("seguro"),
                "declividade": random.uniform(0, 5),
                "distancia_agua": random.uniform(400, 1000),
                "hora": random.randint(8, 12),
                "historico": random.randint(0, 2),
            }
        return {
            "tipo_solo": random.choice(list(TIPOS_SOLO)),
            "chuva_72h": self._gerar_chuva("aleatorio"),
            "declividade": random.uniform(0, 20),
            "distancia_agua": random.uniform(20, 1000),
            "hora": random.randint(8, 17),
            "historico": random.randint(0, 5),
        }

    def simular_cenario_completo(
        self,
        cenario: Cenario = "aleatorio",
        latitude: float = COORDENADAS_PADRAO["latitude"],
        longitude: float = COORDENADAS_PADRAO["longitude"],
        equipamento: Optional[str] = None,
    ) -> Dict:
        """Monta uma leitura completa no contrato das 11 features."""
        params = self._parametros_cenario(cenario)
        equipamento = equipamento or random.choice(list(EQUIPAMENTOS))
        if equipamento not in EQUIPAMENTOS:
            raise ValueError(f"Equipamento inválido: {equipamento}")

        tipo_solo = params["tipo_solo"]
        chuva = round(params["chuva_72h"], 1)
        hora = int(params["hora"])
        if cenario == "borda":
            gps = {
                "latitude": latitude,
                "longitude": longitude,
                "distancia_agua": 98.0,
                "precisao_m": 4.0,
            }
        else:
            gps = self.ler_gps(latitude, longitude, params["distancia_agua"])
        telem = self._telemetria(equipamento)
        hora = max(8, min(16, hora))

        umidade = (
            70.0
            if cenario == "borda"
            else self.ler_sensor_umidade(tipo_solo, chuva / 3.0)
        )

        return {
            "chuva_72h": round(min(100.0, max(0.0, chuva)), 1),
            "umidade_solo": umidade,
            "declividade": min(20.0, self.ler_sensor_declividade(params["declividade"])),
            "distancia_agua": round(min(1000.0, max(5.0, gps["distancia_agua"])), 1),
            "temperatura": round(min(36.0, max(22.0, self.ler_sensor_temperatura(hora))), 1),
            "tipo_solo": tipo_solo,
            "tipo_pneu": telem["tipo_pneu"],
            "peso_equipamento": telem["peso_equipamento"],
            "hora_operacao": hora,
            "historico_atolamentos": int(params["historico"]),
            "equipamento": equipamento,
            "fonte_dados": "IOT",
            "timestamp": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "cenario": cenario,
            "latitude": gps["latitude"],
            "longitude": gps["longitude"],
            "precisao_gps_m": gps["precisao_m"],
        }


def simular_leitura_iot(cenario: str = "aleatorio") -> dict:
    """Atalho usado pelo dashboard — mesma assinatura da função antiga."""
    return SimuladorIoT().simular_cenario_completo(cenario=cenario)  # type: ignore[arg-type]
