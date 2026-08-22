"""
Definição de perfis (roles) e suas permissões no sistema.
Implementa RBAC (Role-Based Access Control).
"""

from enum import Enum
from typing import Set, Dict


class Perfil(str, Enum):
    """Perfis de usuário do sistema."""
    ADMIN = "admin"  # Acesso total
    GESTOR = "gestor"  # Gestão de operações e relatórios
    OPERADOR = "operador"  # Operação de campo
    VISITANTE = "visitante"


class Permissao(str, Enum):
    """Permissões atômicas do sistema."""

    EXECUTAR_PREVISAO = "previsao:executar"

# Mapeamento de perfis para permissões
PERMISSOES_POR_PERFIL: Dict[Perfil, Set[Permissao]] = {
    Perfil.ADMIN: {
        # Admin tem todas as permissões
        Permissao.EXECUTAR_PREVISAO,
    },

    Perfil.GESTOR: {
        Permissao.EXECUTAR_PREVISAO,
    },

    Perfil.OPERADOR: {
        Permissao.EXECUTAR_PREVISAO,
    },

    Perfil.VISITANTE: set()
}

def usuario_tem_permissao(perfil: Perfil, permissao: Permissao) -> bool:
    """
    Verifica se um perfil possui determinada permissão.

    Args:
        perfil: Perfil do usuário
        permissao: Permissão a verificar

    Returns:
        True se o perfil possui a permissão
    """
    return permissao in PERMISSOES_POR_PERFIL.get(perfil, set())


def obter_permissoes(perfil: Perfil) -> Set[Permissao]:
    """Retorna todas as permissões de um perfil."""
    return PERMISSOES_POR_PERFIL.get(perfil, set())
    

def papeis_tem_permissao(
    papeis: list[str],
    permissao: Permissao,
) -> bool:
    """
    Verifica se algum dos papéis do usuário possui determinada permissão.

    Args:
        papeis: Lista de papéis recebidos do sistema de autenticação.
        permissao: Permissão que será verificada.

    Returns:
        True se pelo menos um dos papéis possuir a permissão.
    """

    for papel in papeis:
        try:
            perfil = Perfil(papel)
        except ValueError:
            continue

        if usuario_tem_permissao(perfil, permissao):
            return True

    return False
