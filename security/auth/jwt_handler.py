"""
Gerenciamento de tokens JWT para autenticação do AgroRisk AI.

Este módulo é responsável por:
- criar access tokens;
- validar access tokens;
- extrair as informações contidas no token.
"""

from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from jwt.exceptions import InvalidTokenError


class JWTHandler:
    """Gerencia a criação e validação de tokens JWT."""

    def __init__(
        self,
        secret_key: str,
        algorithm: str = "HS256",
        access_token_expire_minutes: int = 60,
        refresh_token_expire_hours: int = 24,
    ):
        """
        Inicializa o gerenciador de JWT.

        Args:
            secret_key: Chave secreta usada para assinar os tokens.
            algorithm: Algoritmo utilizado para assinar o token.
            access_token_expire_minutes: Validade do access token (60 min).
            refresh_token_expire_hours: Validade do refresh token (24 h).
        """

        if len(secret_key) < 32:
            raise ValueError(
                "A SECRET_KEY deve possuir pelo menos 32 caracteres."
            )

        self.secret_key = secret_key
        self.algorithm = algorithm
        self.access_token_expire = timedelta(
            minutes=access_token_expire_minutes
        )
        self.refresh_token_expire = timedelta(
            hours=refresh_token_expire_hours
        )

    def criar_access_token(
        self,
        dados: dict[str, Any],
        expires_delta: timedelta | None = None,
    ) -> str:
        """
        Cria um access token JWT.

        Args:
            dados: Informações do usuário que serão colocadas no token.
            expires_delta: Sobrescreve a validade padrão (útil em testes).

        Returns:
            Token JWT assinado.
        """

        return self._criar_token(
            dados,
            tipo="access",
            expiracao_delta=(
                expires_delta
                if expires_delta is not None
                else self.access_token_expire
            ),
        )

    def criar_refresh_token(self, dados: dict[str, Any]) -> str:
        """Cria um refresh token JWT com validade de 24 horas."""

        return self._criar_token(
            dados,
            tipo="refresh",
            expiracao_delta=self.refresh_token_expire,
        )

    def _criar_token(
        self,
        dados: dict[str, Any],
        tipo: str,
        expiracao_delta: timedelta,
    ) -> str:
        agora = datetime.now(timezone.utc)
        payload = dados.copy()
        payload.update(
            {
                "iat": agora,
                "exp": agora + expiracao_delta,
                "type": tipo,
            }
        )

        return jwt.encode(
            payload,
            self.secret_key,
            algorithm=self.algorithm,
        )

    def validar_token(self, token: str) -> dict[str, Any]:
        """
        Valida um access token e retorna seu conteúdo.

        Args:
            token: Token JWT recebido na requisição.

        Returns:
            Payload decodificado do token.

        Raises:
            InvalidTokenError: Se o token for inválido ou estiver expirado.
        """

        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm],
            )

            if payload.get("type") != "access":
                raise InvalidTokenError("Tipo de token inválido.")

            if "sub" not in payload:
                raise InvalidTokenError(
                    "Token não contém identificação do usuário."
                )

            return payload

        except jwt.ExpiredSignatureError:
            raise InvalidTokenError("Token expirado.")

        except InvalidTokenError:
            raise InvalidTokenError("Token inválido.")

    def obter_usuario(self, token: str) -> dict[str, Any]:
        """
        Valida o token e retorna as informações do usuário.

        Args:
            token: Token JWT.

        Returns:
            Informações do usuário presentes no token.
        """

        payload = self.validar_token(token)

        role = payload.get("role")

        if not role:
            raise InvalidTokenError(
                "Token não contém perfil do usuário."
            )

        return {
            "user_id": payload["sub"],
            "role": role,
        }
