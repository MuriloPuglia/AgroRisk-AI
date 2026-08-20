"""
Auditoria de eventos de segurança do AgroRisk AI.

Responsável por registrar eventos importantes relacionados à
autenticação, autorização e ações sensíveis da aplicação.
"""

import logging
from typing import Any

from security.crypto.sensitive_data import proteger_dados


logger = logging.getLogger("AgroRisk.audit")


class Auditoria:
    """Registra eventos de segurança da aplicação."""

    @staticmethod
    def registrar(
        evento: str,
        usuario_id: str | None = None,
        detalhes: dict[str, Any] | None = None,
    ) -> None:
        """
        Registra um evento de auditoria.

        Args:
            evento: Nome do evento ocorrido.
            usuario_id: Identificação do usuário relacionado ao evento.
            detalhes: Informações adicionais sobre o evento.
        """

        dados = {
            "evento": evento,
            "usuario_id": usuario_id,
            "detalhes": detalhes or {},
        }

        dados_protegidos = proteger_dados(dados)

        logger.info(
            "AUDITORIA | %s",
            dados_protegidos,
        )


auditoria = Auditoria()
