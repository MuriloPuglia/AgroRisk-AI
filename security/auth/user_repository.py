# -*- coding: utf-8 -*-
"""
Repositório de usuários do AgroRisk AI.

Responsável por:
- carregar usuários do arquivo YAML;
- buscar usuários por login;
- verificar se usuário está ativo;
- salvar/atualizar usuários.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any, Dict, Optional

import yaml

from security.auth.password import PasswordHandler


class UserRepository:
    """Gerencia a persistência de usuários em arquivo YAML."""

    def __init__(self, arquivo: str = "security/auth/users.yaml"):
        """
        Inicializa o repositório de usuários.

        Args:
            arquivo: Caminho para o arquivo YAML de usuários.
        """
        self.arquivo = arquivo
        self._usuarios: Dict[str, Dict[str, Any]] = {}
        self._carregar()

    def _carregar(self) -> None:
        """Carrega os usuários do arquivo YAML."""
        if not os.path.exists(self.arquivo):
            # Criar diretório se não existir
            os.makedirs(os.path.dirname(self.arquivo), exist_ok=True)
            self._usuarios = {}
            self._salvar()
            return

        with open(self.arquivo, encoding="utf-8") as fp:
            dados = yaml.safe_load(fp) or {}

        self._usuarios = dados.get("usuarios", {})

    def _salvar(self) -> None:
        """Salva os usuários no arquivo YAML."""
        os.makedirs(os.path.dirname(self.arquivo), exist_ok=True)

        dados = {
            "usuarios": self._usuarios,
            "metadados": {
                "versao": "1.0",
                "atualizado_em": datetime.now(timezone.utc).isoformat(),
            },
        }

        with open(self.arquivo, "w", encoding="utf-8", newline="\n") as fp:
            yaml.safe_dump(dados, fp, allow_unicode=True, sort_keys=False)

    def buscar_por_login(self, login: str) -> Optional[Dict[str, Any]]:
        """
        Busca um usuário pelo login.

        Args:
            login: Login do usuário (case-insensitive).

        Returns:
            Dados do usuário ou None se não encontrado.
        """
        login_lower = login.lower()
        return self._usuarios.get(login_lower)

    def verificar_ativo(self, login: str) -> bool:
        """
        Verifica se um usuário está ativo.

        Args:
            login: Login do usuário.

        Returns:
            True se o usuário existe e está ativo.
        """
        usuario = self.buscar_por_login(login)
        return usuario is not None and usuario.get("ativo", False)

    def criar_usuario(
        self,
        login: str,
        senha: str,
        nome: str,
        email: str,
        role: str,
        ativo: bool = True,
    ) -> Dict[str, Any]:
        """
        Cria um novo usuário com senha hash bcrypt.

        Args:
            login: Login do usuário (será convertido para lowercase).
            senha: Senha em texto plano.
            nome: Nome completo do usuário.
            email: Email do usuário.
            role: Perfil/papel do usuário (admin, gestor, operador, analista, visitante).
            ativo: Se o usuário está ativo (default: True).

        Returns:
            Dados do usuário criado.

        Raises:
            ValueError: Se o login já existe ou se a senha é inválida.
        """
        login_lower = login.lower()

        if login_lower in self._usuarios:
            raise ValueError(f"Usuário '{login}' já existe.")

        # Validar força da senha
        valida, mensagem = PasswordHandler.validar_forca_senha(senha)
        if not valida:
            raise ValueError(mensagem)

        # Gerar hash da senha
        senha_hash = PasswordHandler.hash_senha(senha)

        # Criar ID único
        timestamp = int(datetime.now(timezone.utc).timestamp())
        usuario_id = f"usr_{timestamp}_{len(self._usuarios) + 1}"

        usuario = {
            "id": usuario_id,
            "login": login_lower,
            "nome": nome,
            "email": email,
            "senha_hash": senha_hash,
            "role": role.lower(),
            "ativo": ativo,
            "criado_em": datetime.now(timezone.utc).isoformat(),
            "tentativas_login": 0,
        }

        self._usuarios[login_lower] = usuario
        self._salvar()

        return usuario

    def atualizar_usuario(
        self,
        login: str,
        **kwargs: Any,
    ) -> Optional[Dict[str, Any]]:
        """
        Atualiza dados de um usuário existente.

        Args:
            login: Login do usuário.
            **kwargs: Campos a atualizar (nome, email, role, ativo, senha).

        Returns:
            Dados do usuário atualizado ou None se não encontrado.
        """
        login_lower = login.lower()
        usuario = self._usuarios.get(login_lower)

        if not usuario:
            return None

        # Campos permitidos para atualização
        campos_permitidos = {"nome", "email", "role", "ativo"}

        for campo, valor in kwargs.items():
            if campo == "senha":
                # Se estiver atualizando a senha, validar e gerar hash
                valida, mensagem = PasswordHandler.validar_forca_senha(valor)
                if not valida:
                    raise ValueError(mensagem)
                usuario["senha_hash"] = PasswordHandler.hash_senha(valor)
            elif campo in campos_permitidos:
                if campo == "role":
                    usuario[campo] = valor.lower()
                else:
                    usuario[campo] = valor

        usuario["atualizado_em"] = datetime.now(timezone.utc).isoformat()
        self._salvar()

        return usuario

    def incrementar_tentativas_login(self, login: str) -> int:
        """
        Incrementa o contador de tentativas de login falhas.

        Args:
            login: Login do usuário.

        Returns:
            Número total de tentativas após incremento.
        """
        login_lower = login.lower()
        usuario = self._usuarios.get(login_lower)

        if not usuario:
            return 0

        tentativas = usuario.get("tentativas_login", 0) + 1
        usuario["tentativas_login"] = tentativas
        self._salvar()

        return tentativas

    def resetar_tentativas_login(self, login: str) -> None:
        """
        Reseta o contador de tentativas de login após sucesso.

        Args:
            login: Login do usuário.
        """
        login_lower = login.lower()
        usuario = self._usuarios.get(login_lower)

        if usuario:
            usuario["tentativas_login"] = 0
            self._salvar()

    def listar_usuarios(self) -> Dict[str, Dict[str, Any]]:
        """
        Lista todos os usuários cadastrados.

        Returns:
            Dicionário com todos os usuários (sem hashes de senha).
        """
        usuarios_publicos = {}

        for login, dados in self._usuarios.items():
            usuario_publico = {
                "id": dados.get("id"),
                "login": dados.get("login"),
                "nome": dados.get("nome"),
                "email": dados.get("email"),
                "role": dados.get("role"),
                "ativo": dados.get("ativo"),
                "criado_em": dados.get("criado_em"),
            }
            usuarios_publicos[login] = usuario_publico

        return usuarios_publicos

    def deletar_usuario(self, login: str) -> bool:
        """
        Remove um usuário do repositório.

        Args:
            login: Login do usuário.

        Returns:
            True se o usuário foi removido, False se não existia.
        """
        login_lower = login.lower()

        if login_lower in self._usuarios:
            del self._usuarios[login_lower]
            self._salvar()
            return True

        return False


# Instância global do repositório
user_repository = UserRepository()
