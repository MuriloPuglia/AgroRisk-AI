import pickle
import numpy as np

from backend.config import settings
from backend.excecoes import ModeloIndisponivelError
from backend.models.request import OperacaoAgricolaRequest
from backend.models.response import PrevisaoRisco
from backend.utils.logger import logger


class ServicoPredicao:
    """Serviço responsável por executar o modelo de previsão de risco."""

    def __init__(self):
        self.modelo = None
        self.encoders = None
        self.scaler = None

        try:
            self._carregar_artefatos()
        except ModeloIndisponivelError as erro:
            logger.error(f"API iniciada sem modelo carregado: {erro}")

    def _carregar_artefatos(self):
        """Carrega o modelo, os encoders e o scaler."""

        try:
            with open(settings.model_path, "rb") as arquivo:
                self.modelo = pickle.load(arquivo)

            with open(settings.encoders_path, "rb") as arquivo:
                self.encoders = pickle.load(arquivo)

            with open(settings.scaler_path, "rb") as arquivo:
                self.scaler = pickle.load(arquivo)

        except (OSError, pickle.UnpicklingError, EOFError) as erro:
            self.modelo = self.encoders = self.scaler = None
            raise ModeloIndisponivelError(str(erro)) from erro

    @property
    def disponivel(self) -> bool:
        return self.modelo is not None

    def prever(self, entrada: OperacaoAgricolaRequest) -> PrevisaoRisco:
        """Executa a previsão de risco para uma operação agrícola."""

        if not self.disponivel:
            self._carregar_artefatos()

        le_solo = self.encoders["tipo_solo"]
        le_pneu = self.encoders["tipo_pneu"]
        le_equipamento = self.encoders["equipamento"]
        le_risco = self.encoders["nivel_risco"]
        dados = {
            "chuva_72h": entrada.chuva_72h,
            "umidade_solo": entrada.umidade_solo,
            "declividade": entrada.declividade,
            "distancia_agua": entrada.distancia_agua,
            "temperatura": entrada.temperatura,

            "tipo_solo": le_solo.transform(
                [entrada.tipo_solo]
            )[0],

            "tipo_pneu": le_pneu.transform(
                [entrada.tipo_pneu]
            )[0],

            "peso_equipamento": entrada.peso_equipamento,
            "hora_operacao": entrada.hora_operacao,
            "historico_atolamentos": entrada.historico_atolamentos,

            "equipamento": le_equipamento.transform(
                [entrada.equipamento]
            )[0],
        }
        ordem_features = [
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

        valores = np.array([
            dados[feature]
            for feature in ordem_features
        ]).reshape(1, -1)

        valores_escalados = self.scaler.transform(valores)

        classe_predita = self.modelo.predict(valores_escalados)[0]

        probabilidades_raw = self.modelo.predict_proba(
            valores_escalados
        )[0]

        nivel_risco = le_risco.inverse_transform(
            [classe_predita]
        )[0]

        probabilidades = {
            nivel: float(probabilidade)
            for nivel, probabilidade in zip(
                le_risco.classes_,
                probabilidades_raw
            )
        }

        probabilidade_baixo = probabilidades.get("BAIXO", 0.0) * 100
        probabilidade_medio = probabilidades.get("MEDIO", 0.0) * 100
        probabilidade_alto = probabilidades.get("ALTO", 0.0) * 100

        score = (
            probabilidade_baixo * 0
            + probabilidade_medio * 50
            + probabilidade_alto * 100
        ) / 100

        if nivel_risco == "BAIXO":
            recomendacao = "Operação liberada. Manter monitoramento das condições."

        elif nivel_risco == "MEDIO":
            recomendacao = "Operação requer atenção. Avaliar as condições antes de iniciar."

        else:
            recomendacao = "Não realizar a operação. Risco elevado identificado."

        fatores_principais = []

        if entrada.umidade_solo >= 70:
            fatores_principais.append("Umidade elevada")

        if entrada.chuva_72h >= 50:
            fatores_principais.append("Chuva acumulada")

        if entrada.declividade >= 10:
            fatores_principais.append("Declividade elevada")

        if entrada.distancia_agua <= 200:
            fatores_principais.append("Proximidade de corpo d'água")

        if entrada.historico_atolamentos > 0:
            fatores_principais.append("Histórico de atolamentos")

        return PrevisaoRisco(
            score=round(score, 2),
            nivel_risco=nivel_risco,
            probabilidade_baixo=round(probabilidade_baixo, 2),
            probabilidade_medio=round(probabilidade_medio, 2),
            probabilidade_alto=round(probabilidade_alto, 2),
            recomendacao=recomendacao,
            fatores_principais=fatores_principais,
        )