"""
Auditoria de eventos de segurança do AgroRisk AI.

Responsável por registrar eventos importantes relacionados à
autenticação, autorização e ações sensíveis da aplicação.
"""

import json
import logging
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional

from security.crypto.sensitive_data import proteger_dados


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
        """Inicializa o logger de auditoria."""

        self.logger = logging.getLogger("auditoria")
        self.logger.setLevel(logging.INFO)

        if not self.logger.handlers:
            file_handler = logging.FileHandler(
                log_file,
                encoding="utf-8",
            )

            file_handler.setLevel(logging.INFO)

            formatter = logging.Formatter(
                "%(asctime)s | %(levelname)s | %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )

            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

    def registrar_evento(
        self,
        tipo_evento: TipoEvento,
        usuario_id: str | None = None,
        recurso: str | None = None,
        detalhes: dict[str, Any] | None = None,
        ip_origem: Optional[str] = None,
        sucesso: bool = True,
    ) -> None:
        """Registra um evento de auditoria."""

        evento = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "tipo": tipo_evento.value,
            "usuario_id": usuario_id,
            "recurso": recurso,
            "ip_origem": ip_origem,
            "sucesso": sucesso,
            "detalhes": detalhes or {},
        }

        dados_protegidos = proteger_dados(evento)

        self.logger.info(
            json.dumps(
                dados_protegidos,
                ensure_ascii=False,
            )
        )

    def registrar(
        self,
        evento: str,
        usuario_id: str | None = None,
        detalhes: dict[str, Any] | None = None,
    ) -> None:
        """
        Método de compatibilidade utilizado pelos módulos de segurança.

        Permite registrar eventos através do formato simplificado usado
        pelo RBAC e pelas dependências de autenticação.
        """

        try:
            tipo_evento = TipoEvento(evento.lower())
        except ValueError:
            tipo_evento = TipoEvento.ERRO

        self.registrar_evento(
            tipo_evento=tipo_evento,
            usuario_id=usuario_id,
            detalhes=detalhes,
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
                "permissao_necessaria": permissao_necessaria,
            },
            ip_origem=ip_origem,
            sucesso=False,
        )


audit_logger = AuditLogger()


class Auditoria:
    """Interface de auditoria compatível com os módulos de segurança."""

    @staticmethod
    def registrar(
        evento: str,
        usuario_id: str | None = None,
        detalhes: dict[str, Any] | None = None,
    ) -> None:
        """Registra um evento através do logger centralizado."""

        audit_logger.registrar(
            evento=evento,
            usuario_id=usuario_id,
            detalhes=detalhes,
        )


auditoria = Auditoria()
