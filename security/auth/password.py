"""
Gerenciamento seguro de senhas do AgroRisk AI.

Responsável por:
- gerar hashes de senhas;
- verificar senhas;
- validar a política de força das senhas.
"""

import bcrypt


class PasswordHandler:
    """Gerencia hashing, verificação e validação de senhas."""

    @staticmethod
    def hash_senha(senha: str) -> str:
        """
        Gera um hash bcrypt para uma senha.

        Args:
            senha: Senha em texto plano.

        Returns:
            Hash bcrypt da senha.
        """

        senha_bytes = senha.encode("utf-8")
        salt = bcrypt.gensalt(rounds=12)
        hash_senha = bcrypt.hashpw(senha_bytes, salt)

        return hash_senha.decode("utf-8")

    @staticmethod
    def verificar_senha(
        senha: str,
        hash_armazenado: str,
    ) -> bool:
        """
        Verifica se uma senha corresponde ao hash armazenado.

        Args:
            senha: Senha fornecida pelo usuário.
            hash_armazenado: Hash armazenado no banco.

        Returns:
            True se a senha estiver correta; False caso contrário.
        """

        senha_bytes = senha.encode("utf-8")
        hash_bytes = hash_armazenado.encode("utf-8")

        return bcrypt.checkpw(senha_bytes, hash_bytes)

    @staticmethod
    def validar_forca_senha(
        senha: str,
    ) -> tuple[bool, str]:
        """
        Verifica se a senha atende à política de segurança.

        Requisitos:
        - mínimo de 8 caracteres;
        - uma letra maiúscula;
        - uma letra minúscula;
        - um número;
        - um caractere especial.

        Returns:
            Tupla contendo:
            - True/False indicando se a senha é válida;
            - mensagem explicando o resultado.
        """

        if len(senha) < 8:
            return False, "A senha deve ter no mínimo 8 caracteres."

        if not any(c.isupper() for c in senha):
            return False, "A senha deve conter pelo menos uma letra maiúscula."

        if not any(c.islower() for c in senha):
            return False, "A senha deve conter pelo menos uma letra minúscula."

        if not any(c.isdigit() for c in senha):
            return False, "A senha deve conter pelo menos um número."

        caracteres_especiais = "!@#$%^&*()_+-=[]{}|;:,.<>?"

        if not any(c in caracteres_especiais for c in senha):
            return False, "A senha deve conter pelo menos um caractere especial."

        return True, "Senha válida."
