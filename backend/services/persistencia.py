import oracledb

from backend.config import settings
from backend.models.request import OperacaoAgricolaRequest
from backend.models.response import PrevisaoRisco


class ServicoPersistencia:
    """Serviço responsável por persistir operações e alertas no Oracle."""

    def _conectar(self):
        """Cria uma conexão com o banco Oracle."""

        return oracledb.connect(
            user=settings.oracle_user,
            password=settings.oracle_password,
            dsn=settings.oracle_dsn,
        )

    def _aplicar_retencao_30_dias(self, cursor) -> None:
        """Remove operações e alertas com mais de 30 dias."""

        cursor.execute(
            """
            DELETE FROM ALERTAS
            WHERE ID_OPERACAO IN (
                SELECT ID
                FROM SENSORES_OPERACAO
                WHERE DATA_COLETA < SYSTIMESTAMP - INTERVAL '30' DAY
            )
            """
        )

        cursor.execute(
            """
            DELETE FROM SENSORES_OPERACAO
            WHERE DATA_COLETA < SYSTIMESTAMP - INTERVAL '30' DAY
            """
        )

    def salvar_operacao(
        self,
        entrada: OperacaoAgricolaRequest,
        previsao: PrevisaoRisco,
    ) -> str:
        """
        Persiste os dados da operação e o resultado da previsão.

        Retorna o ID da operação criada em SENSORES_OPERACAO.
        """

        connection = None
        cursor = None

        try:
            connection = self._conectar()
            cursor = connection.cursor()

            id_operacao = cursor.var(int)

            cursor.execute(
                """
                INSERT INTO SENSORES_OPERACAO (
                    EQUIPAMENTO,
                    CHUVA_72H,
                    UMIDADE_SOLO,
                    DECLIVIDADE,
                    DISTANCIA_AGUA,
                    TEMPERATURA,
                    TIPO_SOLO,
                    TIPO_PNEU,
                    PESO_EQUIPAMENTO,
                    HORA_OPERACAO,
                    HIST_ATOLAMENTOS,
                    FONTE_DADOS,
                    NIVEL_RISCO
                )
                VALUES (
                    :equipamento,
                    :chuva_72h,
                    :umidade_solo,
                    :declividade,
                    :distancia_agua,
                    :temperatura,
                    :tipo_solo,
                    :tipo_pneu,
                    :peso_equipamento,
                    :hora_operacao,
                    :hist_atolamentos,
                    :fonte_dados,
                    :nivel_risco
                )
                RETURNING ID INTO :id_operacao
                """,
                {
                    "equipamento": entrada.equipamento,
                    "chuva_72h": entrada.chuva_72h,
                    "umidade_solo": entrada.umidade_solo,
                    "declividade": entrada.declividade,
                    "distancia_agua": entrada.distancia_agua,
                    "temperatura": entrada.temperatura,
                    "tipo_solo": entrada.tipo_solo,
                    "tipo_pneu": entrada.tipo_pneu,
                    "peso_equipamento": entrada.peso_equipamento,
                    "hora_operacao": entrada.hora_operacao,
                    "hist_atolamentos": entrada.historico_atolamentos,
                    "fonte_dados": entrada.fonte_dados,
                    "nivel_risco": previsao.nivel_risco,
                    "id_operacao": id_operacao,
                },
            )

            operacao_id = str(id_operacao.getvalue()[0])

            cursor.execute(
                """
                INSERT INTO ALERTAS (
                    ID_OPERACAO,
                    EQUIPAMENTO,
                    NIVEL_RISCO,
                    SCORE_RISCO,
                    PROB_ALTO,
                    PROB_MEDIO,
                    PROB_BAIXO,
                    MENSAGEM_ALERTA
                )
                VALUES (
                    :id_operacao,
                    :equipamento,
                    :nivel_risco,
                    :score_risco,
                    :prob_alto,
                    :prob_medio,
                    :prob_baixo,
                    :mensagem_alerta
                )
                """,
                {
                    "id_operacao": int(operacao_id),
                    "equipamento": entrada.equipamento,
                    "nivel_risco": previsao.nivel_risco,
                    "score_risco": previsao.score,
                    "prob_alto": previsao.probabilidade_alto,
                    "prob_medio": previsao.probabilidade_medio,
                    "prob_baixo": previsao.probabilidade_baixo,
                    "mensagem_alerta": previsao.recomendacao,
                },
            )

            self._aplicar_retencao_30_dias(cursor)

            connection.commit()

            return operacao_id

        except oracledb.Error:
            if connection:
                connection.rollback()

            raise

        finally:
            if cursor:
                cursor.close()

            if connection:
                connection.close()
