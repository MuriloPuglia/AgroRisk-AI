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

    # Autenticação
    LOGIN = "login"
    LOGOUT = "logout"
    FALHA_AUTENTICACAO = "falha_autenticacao"
    
    # Tokens
    TOKEN_EMITIDO = "token_emitido"
    TOKEN_EXPIRADO = "token_expirado"
    TOKEN_INVALIDO = "token_invalido"
    TOKEN_REVOGADO = "token_revogado"
    
    # Operações
    PREVISAO_EXECUTADA = "previsao_executada"
    ALERTA_RECONHECIDO = "alerta_reconhecido"
    DADOS_ALTERADOS = "dados_alterados"
    ACESSO_API = "acesso_api"
    
    # Segurança
    ACESSO_NEGADO = "acesso_negado"
    RATE_LIMIT_EXCEDIDO = "rate_limit_excedido"
    
    # Gestão de usuários
    USUARIO_CRIADO = "usuario_criado"
    USUARIO_ALTERADO = "usuario_alterado"
    USUARIO_DESATIVADO = "usuario_desativado"
    
    # Erros
    ERRO = "erro"
    ESTATISTICAS = "estatisticas"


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
            # JSON puro por linha para consulta via GET /auditoria/logs
            file_handler.setFormatter(logging.Formatter("%(message)s"))
            self.logger.addHandler(file_handler)

    def registrar_evento(
        self,
        tipo_evento: TipoEvento,
        usuario_id: str | None = None,
        recurso: str | None = None,
        detalhes: dict[str, Any] | None = None,
        ip_origem: Optional[str] = None,
        sucesso: bool = True,
        recurso_acessado: str | None = None,
    ) -> None:
        """
        Registra um evento de auditoria com todos os campos obrigatórios.

        Campos obrigatórios (7):
        1. timestamp: ISO 8601 com timezone UTC
        2. usuario_id: ID interno do usuário (não o login)
        3. ip_origem: IP de origem da requisição
        4. recurso_acessado: endpoint/rota/página
        5. sucesso: boolean indicando sucesso ou falha
        6. tipo_evento: tipo do evento
        7. detalhes: payload de entrada/saída (mascarado)
        """

        evento = {
            # Campo 1: Timestamp ISO 8601 com timezone
            "timestamp": datetime.now(timezone.utc).isoformat(),
            
            # Campo 2: Tipo do evento
            "tipo_evento": tipo_evento.value,
            
            # Campo 3: ID do usuário (não login)
            "usuario_id": usuario_id,
            
            # Campo 4: IP de origem
            "ip_origem": ip_origem,
            
            # Campo 5: Recurso acessado (aceita recurso ou recurso_acessado)
            "recurso_acessado": recurso_acessado or recurso,
            
            # Campo 6: Sucesso ou falha
            "sucesso": sucesso,
            
            # Campo 7: Detalhes mascarados
            "detalhes": detalhes or {},
        }

        # Aplicar mascaramento de dados sensíveis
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
