# -*- coding: utf-8 -*-
"""
Script para criar os 5 usuários padrão do AgroRisk AI.

Executar uma única vez para popular o arquivo users.yaml:
    python security/auth/criar_usuarios_padrao.py
"""

from __future__ import annotations

import sys
import os

# Adicionar raiz do projeto ao path
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from security.auth.user_repository import user_repository


#Usuários padrão conforme especificação da Sprint 4
USUARIOS_PADRAO = [
    {
        "login": "admin",
        "senha": "Admin123#",
        "nome": "Administrador do Sistema",
        "email": "admin@agrorisk.local",
        "role": "admin",
    },
    {
        "login": "gestor",
        "senha": "Gestor123#",
        "nome": "Gestor de Operações",
        "email": "gestor@agrorisk.local",
        "role": "gestor",
    },
    {
        "login": "operador",
        "senha": "Operador123#",
        "nome": "Operador de Campo",
        "email": "operador@agrorisk.local",
        "role": "operador",
    },
    {
        "login": "analista",
        "senha": "Analista123#",
        "nome": "Analista de Risco",
        "email": "analista@agrorisk.local",
        "role": "analista",
    },
    {
        "login": "visitante",
        "senha": "Visitante123#",
        "nome": "Visitante Externo",
        "email": "visitante@agrorisk.local",
        "role": "visitante",
    },
]


def criar_usuarios_padrao() -> None:
    """Cria os 5 usuários padrão no arquivo users.yaml."""
    print("=" * 70)
    print("Criando usuários padrão do AgroRisk AI")
    print("=" * 70)

    for dados in USUARIOS_PADRAO:
        login = dados["login"]
        
        # Verificar se já existe
        existente = user_repository.buscar_por_login(login)
        
        if existente:
            print(f"  [SKIP] Usuário '{login}' já existe (role: {existente['role']})")
            continue

        try:
            usuario = user_repository.criar_usuario(
                login=dados["login"],
                senha=dados["senha"],
                nome=dados["nome"],
                email=dados["email"],
                role=dados["role"],
                ativo=True,
            )
            print(f"  [OK] Usuário '{login}' criado com sucesso (ID: {usuario['id']})")
        
        except ValueError as e:
            print(f"  [ERRO] Falha ao criar '{login}': {e}")

    print()
    print("=" * 70)
    print("Usuários criados com sucesso!")
    print("Arquivo: security/auth/users.yaml")
    print("=" * 70)
    print()
    print("Credenciais de acesso:")
    print("-" * 70)
    for dados in USUARIOS_PADRAO:
        print(f"  {dados['login']:12} / {dados['senha']:15} (perfil: {dados['role']})")
    print("-" * 70)


if __name__ == "__main__":
    criar_usuarios_padrao()
