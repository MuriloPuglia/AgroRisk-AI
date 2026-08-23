"""
Criptografia de dados sensíveis do AgroRisk AI.

Responsável por:
- criptografar dados que precisam ser recuperados posteriormente;
- descriptografar dados criptografados;
- utilizar uma chave armazenada de forma segura nas configurações.
"""

from cryptography.fernet import Fernet, InvalidToken

from backend.config import settings


class EncryptionHandler:
    """Gerencia criptografia e descriptografia de dados sensíveis."""

    def __init__(self, encryption_key: str):
        """
        Inicializa o gerenciador de criptografia.

        Args:
            encryption_key: Chave Fernet usada para criptografia.
        """

        if not encryption_key:
            raise ValueError(
                "A chave de criptografia não foi configurada."
            )

        try:
            self.fernet = Fernet(encryption_key.encode("utf-8"))
        except ValueError as erro:
            raise ValueError(
                "A chave de criptografia é inválida."
            ) from erro

    def criptografar(self, dado: str) -> str:
        """
        Criptografa um dado.

        Args:
            dado: Texto que será criptografado.

        Returns:
            Dado criptografado em formato de texto.
        """

        if not isinstance(dado, str):
            raise TypeError("O dado deve ser uma string.")

        dado_bytes = dado.encode("utf-8")

        return self.fernet.encrypt(dado_bytes).decode("utf-8")

    def descriptografar(self, dado_criptografado: str) -> str:
        """
        Descriptografa um dado.

        Args:
            dado_criptografado: Texto criptografado.

        Returns:
            Texto original.

        Raises:
            ValueError: Se o dado não puder ser descriptografado.
        """

        try:
            dado_bytes = dado_criptografado.encode("utf-8")

            return self.fernet.decrypt(dado_bytes).decode("utf-8")

        except InvalidToken as erro:
            raise ValueError(
                "Não foi possível descriptografar o dado."
            ) from erro


encryption_handler = EncryptionHandler(
    settings.encryption_key
)
