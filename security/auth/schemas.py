"""
Schemas para autenticação do AgroRisk AI.
"""

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """Dados enviados para realizar login."""

    login: str = Field(
        ...,
        min_length=1,
        description="Login ou email do usuário",
    )

    senha: str = Field(
        ...,
        min_length=1,
        description="Senha do usuário",
    )


class TokenResponse(BaseModel):
    """Resposta retornada após autenticação."""

    access_token: str
    token_type: str = "bearer"
