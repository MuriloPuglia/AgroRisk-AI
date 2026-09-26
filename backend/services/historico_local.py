"""
Histórico local de operações, usado quando o Oracle está indisponível.

Cada previsão feita offline vira uma linha em CSV com as mesmas
informações que iriam para SENSORES_OPERACAO + ALERTAS, para que os
relatórios continuem funcionando sem banco.
"""

import csv
import threading
from datetime import datetime
from pathlib import Path

import pandas as pd

from backend.models.request import OperacaoAgricolaRequest
from backend.models.response import PrevisaoRisco

COLUNAS = [
    "operacao_id", "data_coleta", "equipamento", "regiao", "fonte_dados",
    "chuva_72h", "umidade_solo", "declividade", "distancia_agua", "temperatura",
    "tipo_solo", "tipo_pneu", "peso_equipamento", "hora_operacao",
    "historico_atolamentos", "nivel_risco", "score_risco",
    "prob_baixo", "prob_medio", "prob_alto",
]


class HistoricoLocal:

    def __init__(self, caminho: Path):
        self.caminho = Path(caminho)
        self._lock = threading.Lock()

    def registrar(self, operacao_id: str, entrada: OperacaoAgricolaRequest, previsao: PrevisaoRisco) -> None:
        linha = {
            **entrada.model_dump(include=set(COLUNAS)),
            "operacao_id": operacao_id,
            "data_coleta": datetime.now().isoformat(timespec="seconds"),
            "nivel_risco": previsao.nivel_risco,
            "score_risco": previsao.score,
            "prob_baixo": previsao.probabilidade_baixo,
            "prob_medio": previsao.probabilidade_medio,
            "prob_alto": previsao.probabilidade_alto,
        }
        with self._lock:
            self.caminho.parent.mkdir(parents=True, exist_ok=True)
            novo = not self.caminho.exists()
            with open(self.caminho, "a", newline="", encoding="utf-8") as arquivo:
                escritor = csv.DictWriter(arquivo, fieldnames=COLUNAS)
                if novo:
                    escritor.writeheader()
                escritor.writerow(linha)

    def carregar(self) -> pd.DataFrame:
        if not self.caminho.exists():
            return pd.DataFrame(columns=COLUNAS)
        with self._lock:
            df = pd.read_csv(self.caminho, encoding="utf-8")
        df["data_coleta"] = pd.to_datetime(df["data_coleta"], errors="coerce")
        return df
