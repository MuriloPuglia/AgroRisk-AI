import time

import oracledb

from backend.config import settings
from backend.models.request import OperacaoAgricolaRequest
from backend.models.response import PrevisaoRisco
from backend.utils.logger import logger

VIEWS_RELATORIO = {
    "VW_RISCO_POR_EQUIPAMENTO",
    "VW_RISCO_POR_REGIAO",
    "VW_RISCO_POR_TIPO_OPERACAO",
    "VW_TENDENCIA_DIARIA",
}


class BancoNaoConfiguradoError(Exception):
    """Credenciais do Oracle ausentes; o sistema opera em modo offline."""


class BancoEmPausaError(Exception):
    """Oracle falhou há pouco; novas conexões são evitadas até o fim da pausa."""


class ServicoPersistencia:
    """Serviço responsável por persistir operações e alertas no Oracle."""

    def __init__(self, tentativas: int | None = None, espera_inicial: float = 0.5):
        self.tentativas = tentativas or settings.oracle_tentativas
        self.espera_inicial = espera_inicial
        self._em_pausa_ate = 0.0

    @property
    def configurado(self) -> bool:
        return bool(settings.oracle_user and settings.oracle_password and settings.oracle_dsn)

    def _conectar(self):
        """Abre conexão com retry e backoff exponencial."""

        if not self.configurado:
            raise BancoNaoConfiguradoError("ORACLE_USER/ORACLE_PASSWORD/ORACLE_DSN não definidos.")

        # Sem a pausa, cada requisição com o banco fora do ar esperaria
        # todas as tentativas antes de cair no fallback.
        if time.monotonic() < self._em_pausa_ate:
            raise BancoEmPausaError("Oracle indisponível recentemente; usando fallback.")

        for tentativa in range(1, self.tentativas + 1):
            try:
                connection = oracledb.connect(
                    user=settings.oracle_user,
                    password=settings.oracle_password,
                    dsn=settings.oracle_dsn,
                    tcp_connect_timeout=settings.oracle_timeout_segundos,
                )
                connection.call_timeout = settings.oracle_timeout_segundos * 1000
                return connection

            except oracledb.Error as erro:
                if tentativa == self.tentativas:
                    self._em_pausa_ate = time.monotonic() + settings.oracle_pausa_apos_falha_segundos
                    raise
                espera = self.espera_inicial * 2 ** (tentativa - 1)
                logger.warning(
                    f"Conexão Oracle falhou (tentativa {tentativa}/{self.tentativas}): {erro}. "
                    f"Nova tentativa em {espera:.1f}s"
                )
                time.sleep(espera)

    def consultar_view(self, view: str) -> list[dict]:
        """Lê uma view analítica e devolve as linhas como dicionários."""

        if view not in VIEWS_RELATORIO:
            raise ValueError(f"View não permitida: {view}")

        connection = self._conectar()
        try:
            with connection.cursor() as cursor:
                cursor.execute(f"SELECT * FROM {view}")
                colunas = [coluna[0].lower() for coluna in cursor.description]
                return [dict(zip(colunas, linha)) for linha in cursor.fetchall()]
        finally:
            connection.close()

    def listar_alertas(self, nivel_risco: str | None = None, limite: int = 20) -> list[dict]:
        """Lista alertas persistidos com sua chave e estado de reconhecimento."""
        connection = self._conectar()
        cursor = None
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT *
                FROM (
                    SELECT
                        a.ID_ALERTA,
                        a.ID_OPERACAO,
                        a.EQUIPAMENTO,
                        a.NIVEL_RISCO,
                        a.SCORE_RISCO,
                        a.DATA_ALERTA,
                        s.REGIAO,
                        a.RECONHECIDO_POR,
                        a.RECONHECIDO_EM
                    FROM ALERTAS a
                    LEFT JOIN SENSORES_OPERACAO s ON s.ID = a.ID_OPERACAO
                    WHERE (:nivel_risco IS NULL OR a.NIVEL_RISCO = :nivel_risco)
                    ORDER BY a.SCORE_RISCO DESC, a.ID_ALERTA DESC
                )
                WHERE ROWNUM <= :limite
                """,
                {"nivel_risco": nivel_risco, "limite": limite},
            )
            colunas = [coluna[0].lower() for coluna in cursor.description]
            return [dict(zip(colunas, linha)) for linha in cursor.fetchall()]
        finally:
            if cursor:
                cursor.close()
            connection.close()

    @staticmethod
    def _alerta_por_id(cursor, id_alerta: int) -> dict | None:
        cursor.execute(
            """
            SELECT
                a.ID_ALERTA,
                a.ID_OPERACAO,
                a.EQUIPAMENTO,
                a.NIVEL_RISCO,
                a.SCORE_RISCO,
                a.DATA_ALERTA,
                s.REGIAO,
                a.RECONHECIDO_POR,
                a.RECONHECIDO_EM
            FROM ALERTAS a
            LEFT JOIN SENSORES_OPERACAO s ON s.ID = a.ID_OPERACAO
            WHERE a.ID_ALERTA = :id_alerta
            """,
            {"id_alerta": id_alerta},
        )
        linha = cursor.fetchone()
        if linha is None:
            return None
        colunas = [coluna[0].lower() for coluna in cursor.description]
        return dict(zip(colunas, linha))

    def reconhecer_alerta(self, id_alerta: int, usuario_id: str) -> dict | None:
        """Grava o primeiro reconhecimento e retorna o estado persistido."""
        connection = self._conectar()
        cursor = None
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE ALERTAS
                SET RECONHECIDO_POR = :usuario_id,
                    RECONHECIDO_EM = SYSTIMESTAMP
                WHERE ID_ALERTA = :id_alerta
                  AND RECONHECIDO_EM IS NULL
                """,
                {"usuario_id": usuario_id, "id_alerta": id_alerta},
            )
            if cursor.rowcount:
                connection.commit()
            else:
                connection.rollback()
            return self._alerta_por_id(cursor, id_alerta)
        except Exception:
            connection.rollback()
            raise
        finally:
            if cursor:
                cursor.close()
            connection.close()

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
                    REGIAO,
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
                    :regiao,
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
                    "regiao": entrada.regiao,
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

        except Exception:
            if connection:
                connection.rollback()

            raise

        finally:
            if cursor:
                cursor.close()

            if connection:
                connection.close()
