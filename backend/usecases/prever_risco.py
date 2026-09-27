"""
Caso de uso: prever o risco de uma operação agrícola.

Orquestra predição → persistência (com fallback) → auditoria, sem
depender da camada HTTP. Os serviços são injetados para permitir testes
com dublês.
"""

import time
from dataclasses import dataclass

from backend.models.request import OperacaoAgricolaRequest
from backend.models.response import PrevisaoRisco
from backend.utils.logger import logger
from security.audit.logger import TipoEvento


@dataclass
class ResultadoPrevisao:
    operacao_id: str
    previsao: PrevisaoRisco
    persistido_no_oracle: bool


class PreverRisco:

    def __init__(self, servico_predicao, servico_persistencia, historico_local, auditoria):
        self.servico_predicao = servico_predicao
        self.servico_persistencia = servico_persistencia
        self.historico_local = historico_local
        self.auditoria = auditoria

    def executar(
        self,
        entrada: OperacaoAgricolaRequest,
        usuario_id: str | None,
        ip_origem: str | None,
        recurso: str,
    ) -> ResultadoPrevisao:
        previsao = self.servico_predicao.prever(entrada)

        # Banco offline não pode derrubar a previsão: o operador em campo
        # precisa da resposta mesmo sem conectividade com o Oracle.
        try:
            operacao_id = self.servico_persistencia.salvar_operacao(entrada, previsao)
            persistido = True
            logger.info(f"Operação {operacao_id} salva no Oracle")
        except Exception as erro:
            operacao_id = f"SIM-{int(time.time() * 1000)}"
            persistido = False
            logger.warning(f"Oracle indisponível ({erro}). Operação registrada como {operacao_id}")
            try:
                self.historico_local.registrar(operacao_id, entrada, previsao)
            except OSError as erro_local:
                logger.error(f"Falha ao gravar histórico local de {operacao_id}: {erro_local}")

        self.auditoria.registrar_evento(
            tipo_evento=TipoEvento.PREVISAO_EXECUTADA,
            usuario_id=usuario_id,
            ip_origem=ip_origem,
            recurso_acessado=recurso,
            sucesso=True,
            detalhes={
                "operacao_id": operacao_id,
                "persistido_no_oracle": persistido,
                "regiao": entrada.regiao,
                "entrada": entrada.model_dump(exclude={"fonte_dados", "operador_id", "gleba_id", "regiao"}),
                "score": previsao.score,
                "nivel_risco": previsao.nivel_risco,
                "recomendacao": previsao.recomendacao,
            },
        )

        return ResultadoPrevisao(operacao_id, previsao, persistido)
