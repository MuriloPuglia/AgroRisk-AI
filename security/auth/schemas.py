"""
Schemas para autenticação do AgroRisk AI.
"""

from pydantic import BaseModel, Field, field_validator

from security.crypto.sensitive_data import validar_input_string


class LoginRequest(BaseModel):
    """Dados enviados para realizar login."""

    login: str = Field(
        ...,
        min_length=1,
        max_length=64,
        description="Login ou email do usuário",
    )

    senha: str = Field(
        ...,
        min_length=1,
        max_length=128,
        description="Senha do usuário",
    )

    @field_validator("login", "senha")
    @classmethod
    def sanitizar_campos(cls, valor: str) -> str:
        valido, resultado = validar_input_string(valor, max_length=128)
        if not valido:
            raise ValueError(resultado)
        return resultado


class TokenResponse(BaseModel):
    """Resposta retornada após autenticação."""

    access_token: str
    token_type: str = "bearer"
    refresh_token: str | None = None
