# -*- coding: utf-8 -*-
"""
Contrato de dados da camada de integração.

Este módulo é a fonte única dos nomes, enums e faixas que o modelo,
o banco (`SENSORES_OPERACAO`) e o backend esperam receber.
Qualquer fonte (Open-Meteo, IoT simulado ou cadastro) precisa
desembarcar neste formato antes de seguir no fluxo.
"""

from typing import Dict, Tuple

# Mesma ordem usada em python/modelo_ml.py e dashboard/app.py
FEATURES = [
    "chuva_72h",
    "umidade_solo",
    "declividade",
    "distancia_agua",
    "temperatura",
    "tipo_solo",
    "tipo_pneu",
    "peso_equipamento",
    "hora_operacao",
    "historico_atolamentos",
    "equipamento",
]

EQUIPAMENTOS = ("Trator", "Colheitadeira", "Pulverizador")
TIPOS_SOLO = ("argiloso", "franco", "arenoso")
TIPOS_PNEU = ("padrao", "esteira", "alta_flutuacao")
FONTES = ("MANUAL", "IOT", "API")

# Limites físicos / de negócio — rejeitam o payload se estourarem
LIMITES: Dict[str, Tuple[float, float]] = {
    "chuva_72h": (0.0, 200.0),
    "umidade_solo": (0.0, 100.0),
    "declividade": (0.0, 30.0),
    "distancia_agua": (1.0, 2000.0),
    "temperatura": (0.0, 45.0),
    "peso_equipamento": (5000.0, 15000.0),
    "hora_operacao": (6.0, 18.0),
    "historico_atolamentos": (0.0, 20.0),
}

# Faixa observada no dataset de treino — gera aviso, não erro
FAIXA_TREINO: Dict[str, Tuple[float, float]] = {
    "chuva_72h": (0.0, 100.0),
    "umidade_solo": (0.0, 100.0),
    "declividade": (0.0, 20.0),
    "distancia_agua": (5.0, 1000.0),
    "temperatura": (24.0, 36.0),
    "peso_equipamento": (7000.0, 14918.0),
    "hora_operacao": (8.0, 16.0),
    "historico_atolamentos": (0.0, 6.0),
}

# Glebas agrícolas para o seletor de cidade no dashboard
CIDADES_GLEBA = [
    {"label": "Campinas/SP", "cidade": "Campinas", "estado": "SP",
     "latitude": -22.9099, "longitude": -47.0626},
    {"label": "Ribeirão Preto/SP", "cidade": "Ribeirão Preto", "estado": "SP",
     "latitude": -21.1775, "longitude": -47.8103},
    {"label": "Sorriso/MT", "cidade": "Sorriso", "estado": "MT",
     "latitude": -12.5428, "longitude": -55.7211},
    {"label": "Rio Verde/GO", "cidade": "Rio Verde", "estado": "GO",
     "latitude": -17.7981, "longitude": -50.9281},
    {"label": "Londrina/PR", "cidade": "Londrina", "estado": "PR",
     "latitude": -23.3045, "longitude": -51.1696},
    {"label": "Uberaba/MG", "cidade": "Uberaba", "estado": "MG",
     "latitude": -19.7475, "longitude": -47.9319},
    {"label": "Dourados/MS", "cidade": "Dourados", "estado": "MS",
     "latitude": -22.2211, "longitude": -54.8056},
    {"label": "Passo Fundo/RS", "cidade": "Passo Fundo", "estado": "RS",
     "latitude": -28.2624, "longitude": -52.4090},
    {"label": "Barreiras/BA", "cidade": "Barreiras", "estado": "BA",
     "latitude": -12.1440, "longitude": -44.9968},
    {"label": "Balsas/MA", "cidade": "Balsas", "estado": "MA",
     "latitude": -7.5321, "longitude": -46.0372},
]

# Gleba padrão para demos (região agrícola de Campinas/SP)
COORDENADAS_PADRAO = {
    "cidade": CIDADES_GLEBA[0]["cidade"],
    "estado": CIDADES_GLEBA[0]["estado"],
    "latitude": CIDADES_GLEBA[0]["latitude"],
    "longitude": CIDADES_GLEBA[0]["longitude"],
}

UNIDADES = {
    "chuva_72h": "mm",
    "umidade_solo": "%",
    "declividade": "graus",
    "distancia_agua": "m",
    "temperatura": "°C",
    "peso_equipamento": "kg",
    "hora_operacao": "h",
    "historico_atolamentos": "ocorrencias",
}


def resolver_gleba(label: str) -> dict:
    """Localiza uma cidade do catálogo pelo rótulo do seletor."""
    for item in CIDADES_GLEBA:
        if item["label"] == label:
            return dict(item)
    return {**COORDENADAS_PADRAO, "label": "Campinas/SP"}


def extrair_features(dados: dict) -> dict:
    """Devolve somente as 11 features do modelo, na ordem do contrato."""
    return {nome: dados[nome] for nome in FEATURES}
