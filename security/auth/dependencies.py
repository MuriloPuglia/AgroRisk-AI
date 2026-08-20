"""
Dependências de autenticação e autorização da API.

Responsável por:
- extrair o token Bearer da requisição;
- validar o JWT;
- identificar o usuário e seu perfil;
- verificar permissões RBAC.
"""

from typing import Any

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError

from security.auth.jwt_handler import JWTHandler
from security.rbac.roles import Perfil, Permissao, usuario_tem_permissao
from security.audit import auditoria
from backend.config import settings


# Extrai o token do header:
# Authorization: Bearer <token>
security = HTTPBearer()


# Instância do gerenciador JWT usando a chave do .env
jwt_handler = JWTHandler(
    secret_key=settings.jwt_secret_key
)


def obter_usuario_atual(
    credenciais: HTTPAuthorizationCredentials = Depends(security),
) -> dict[str, Any]:
    """
    Valida o JWT e retorna os dados do usuário autenticado.
    """

    token = credenciais.credentials

    try:
        return jwt_handler.obter_usuario(token)

    except InvalidTokenError:
        auditoria.registrar(
            evento="TOKEN_INVALIDO"
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido ou expirado.",
            headers={"WWW-Authenticate": "Bearer"},
        )


def requer_permissao(permissao: Permissao):
    """
    Cria uma dependência que exige determinada permissão RBAC.
    """

    def verificar_permissao(
        usuario: dict[str, Any] = Depends(obter_usuario_atual),
    ) -> dict[str, Any]:

        try:
            perfil = Perfil(usuario["role"])
        except (KeyError, ValueError):
            auditoria.registrar(
                evento="PERFIL_INVALIDO",
                usuario_id=usuario.get("user_id"),
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Perfil de usuário inválido.",
            )

        if not usuario_tem_permissao(perfil, permissao):
            auditoria.registrar(
                evento="PERMISSAO_NEGADA",
                usuario_id=usuario.get("user_id"),
                detalhes={
                    "perfil": perfil.value,
                    "permissao": permissao.value,
                }
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Usuário não possui permissão para esta ação.",
            )

        return usuario

    return verificar_permissao
