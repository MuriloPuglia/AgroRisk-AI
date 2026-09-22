"""
Serviço responsável pela autenticação dos usuários.

Responsável por:
- verificar as credenciais;
- validar se o usuário está ativo;
- gerar o access token JWT.
"""

from typing import Any

from fastapi import HTTPException, status

from security.auth.password import PasswordHandler
from security.auth.jwt_handler import JWTHandler
from security.auth.schemas import LoginRequest, TokenResponse
from backend.config import settings


class AuthService:
    """Gerencia o processo de autenticação dos usuários."""

    def __init__(self):
        self.jwt_handler = JWTHandler(
            secret_key=settings.jwt_secret_key
        )

    def autenticar(
        self,
        dados: LoginRequest,
        usuario: dict[str, Any],
    ) -> TokenResponse:
        """
        Autentica um usuário e gera um access token JWT.

        Args:
            dados: Credenciais fornecidas no login.
            usuario: Dados do usuário encontrados no banco.

        Returns:
            Token JWT para acesso à API.
        """

        if not usuario:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Credenciais inválidas.",
            )

        if not usuario.get("ativo", False):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Usuário inativo.",
            )

        senha_valida = PasswordHandler.verificar_senha(
            dados.senha,
            usuario["senha_hash"],
        )

        if not senha_valida:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Credenciais inválidas.",
            )

        claims = {
            "sub": str(usuario["id"]),
            "role": usuario["role"],
        }
        access_token = self.jwt_handler.criar_access_token(claims)
        refresh_token = self.jwt_handler.criar_refresh_token(claims)

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
        )
