"""
Sistema de logging de auditoria do AgroRisk AI.

Registra ações relevantes dos usuários para permitir
rastreabilidade de acesso, operações e decisões do sistema.
"""

import json
import logging
from datetime import datetime, timezone
from enum import Enum
from typing import Optional


class TipoEvento(str, Enum):
    """Tipos de eventos relevantes para auditoria."""

    LOGIN = "login"
    LOGOUT = "logout"
    PREVISAO = "previsao"
    ESTATISTICAS = "estatisticas"
    ACESSO_NEGADO = "acesso_negado"
    ERRO = "erro"


class AuditLogger:
    """Logger responsável pelos registros de auditoria."""

    def __init__(self, log_file: str = "auditoria.log"):
        """
        Inicializa o logger de auditoria.

        Args:
            log_file: Caminho do arquivo onde os eventos serão registrados.
        """

        self.logger = logging.getLogger("auditoria")
        self.logger.setLevel(logging.INFO)

        if not self.logger.handlers:
            file_handler = logging.FileHandler(
                log_file,
                encoding="utf-8"
            )

            file_handler.setLevel(logging.INFO)

            formatter = logging.Formatter(
                "%(asctime)s | %(levelname)s | %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S"
            )

            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

    def registrar_evento(
        self,
        tipo_evento: TipoEvento,
        usuario_id: str,
        recurso: str,
        detalhes: Optional[dict] = None,
        ip_origem: Optional[str] = None,
        sucesso: bool = True,
    ) -> None:
        """
        Registra um evento de auditoria.

        Args:
            tipo_evento: Tipo da ação realizada.
            usuario_id: Usuário responsável pela ação.
            recurso: Endpoint ou recurso acessado.
            detalhes: Informações adicionais relevantes.
            ip_origem: IP de origem da requisição.
            sucesso: Indica se a ação foi concluída com sucesso.
        """

        evento = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "tipo": tipo_evento.value,
            "usuario_id": usuario_id,
            "recurso": recurso,
            "ip_origem": ip_origem,
            "sucesso": sucesso,
            "detalhes": detalhes or {},
        }

        self.logger.info(
            json.dumps(
                evento,
                ensure_ascii=False
            )
        )

    def registrar_login(
        self,
        usuario_id: str,
        ip_origem: Optional[str] = None,
        sucesso: bool = True,
    ) -> None:
        """Registra uma tentativa de login."""

        self.registrar_evento(
            tipo_evento=TipoEvento.LOGIN,
            usuario_id=usuario_id,
            recurso="autenticacao",
            ip_origem=ip_origem,
            sucesso=sucesso,
        )

    def registrar_acesso_negado(
        self,
        usuario_id: str,
        recurso: str,
        permissao_necessaria: str,
        ip_origem: Optional[str] = None,
    ) -> None:
        """Registra uma tentativa de acesso sem permissão."""

        self.registrar_evento(
            tipo_evento=TipoEvento.ACESSO_NEGADO,
            usuario_id=usuario_id,
            recurso=recurso,
            detalhes={
                "permissao_necessaria": permissao_necessaria
            },
            ip_origem=ip_origem,
            sucesso=False,
        )


audit_logger = AuditLogger()
