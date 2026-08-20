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
        access_token_expire_minutes: int = 30,
    ):
        """
        Inicializa o gerenciador de JWT.

        Args:
            secret_key: Chave secreta usada para assinar os tokens.
            algorithm: Algoritmo utilizado para assinar o token.
            access_token_expire_minutes: Tempo de validade do token.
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

    def criar_access_token(self, dados: dict[str, Any]) -> str:
        """
        Cria um access token JWT.

        Args:
            dados: Informações do usuário que serão colocadas no token.

        Returns:
            Token JWT assinado.
        """

        agora = datetime.now(timezone.utc)
        expiracao = agora + self.access_token_expire

        payload = dados.copy()

        payload.update(
            {
                "iat": agora,
                "exp": expiracao,
                "type": "access",
            }
        )

        token = jwt.encode(
            payload,
            self.secret_key,
            algorithm=self.algorithm,
        )

        return token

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
