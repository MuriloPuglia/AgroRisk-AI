"""
Relatórios de risco para o dashboard.

Lê as views analíticas do Oracle (sql/04_views_analiticas.sql) e, se o
banco estiver indisponível, calcula as mesmas agregações a partir do
histórico local, devolvendo os mesmos campos nos dois casos.
"""

from datetime import date, datetime, timedelta

import oracledb
import pandas as pd

from backend.services.historico_local import HistoricoLocal
from backend.services.persistencia import (
    BancoEmPausaError,
    BancoNaoConfiguradoError,
    ServicoPersistencia,
)
from backend.utils.logger import logger

REGIAO_NAO_INFORMADA = "Não informada"
FALHAS_DO_BANCO = (BancoNaoConfiguradoError, BancoEmPausaError, oracledb.Error)


class ServicoRelatorios:

    def __init__(self, persistencia: ServicoPersistencia, historico_local: HistoricoLocal):
        self.persistencia = persistencia
        self.historico_local = historico_local

    def risco_por_equipamento(self) -> tuple[str, list[dict]]:
        return self._obter(
            "VW_RISCO_POR_EQUIPAMENTO",
            lambda df: _agregar_por(df, "equipamento"),
        )

    def risco_por_regiao(self) -> tuple[str, list[dict]]:
        fonte, dados = self._obter(
            "VW_RISCO_POR_REGIAO",
            lambda df: _agregar_por(df.fillna({"regiao": REGIAO_NAO_INFORMADA}), "regiao"),
        )
        for linha in dados:
            linha["regiao"] = linha["regiao"] or REGIAO_NAO_INFORMADA
        return fonte, dados

    def tendencia_diaria(self, dias: int) -> tuple[str, list[dict]]:
        fonte, dados = self._obter("VW_TENDENCIA_DIARIA", _agregar_por_dia)
        inicio = date.today() - timedelta(days=dias - 1)
        for linha in dados:
            if isinstance(linha["data"], datetime):
                linha["data"] = linha["data"].date()
        dados = [linha for linha in dados if linha["data"] >= inicio]
        return fonte, sorted(dados, key=lambda linha: linha["data"])

    def _obter(self, view: str, agregar_local) -> tuple[str, list[dict]]:
        try:
            return "oracle", self.persistencia.consultar_view(view)
        except FALHAS_DO_BANCO as erro:
            logger.info(f"{view} indisponível no Oracle ({type(erro).__name__}); usando histórico local")
            return "historico_local", agregar_local(self.historico_local.carregar())


def _agregar_por(df: pd.DataFrame, chave: str) -> list[dict]:
    if df.empty:
        return []
    niveis = pd.get_dummies(df["nivel_risco"]).reindex(columns=["ALTO", "MEDIO", "BAIXO"], fill_value=0)
    base = pd.concat([df[[chave, "score_risco"]], niveis], axis=1)
    grupos = base.groupby(chave)
    resultado = pd.DataFrame({
        "total_operacoes": grupos.size(),
        "pct_alto": grupos["ALTO"].mean() * 100,
        "pct_medio": grupos["MEDIO"].mean() * 100,
        "pct_baixo": grupos["BAIXO"].mean() * 100,
        "score_medio": grupos["score_risco"].mean(),
    }).round(2).reset_index()
    return resultado.to_dict("records")


def _agregar_por_dia(df: pd.DataFrame) -> list[dict]:
    df = df.dropna(subset=["data_coleta"])
    if df.empty:
        return []
    base = df.assign(data=df["data_coleta"].dt.date, alto=df["nivel_risco"].eq("ALTO"))
    grupos = base.groupby("data")
    resultado = pd.DataFrame({
        "total_operacoes": grupos.size(),
        "score_medio": grupos["score_risco"].mean().round(2),
        "alertas_alto": grupos["alto"].sum(),
    }).reset_index()
    return resultado.to_dict("records")
