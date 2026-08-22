# -*- coding: utf-8 -*-
"""
Gera o hash bcrypt de uma senha para colar em `config_auth.yaml`.

    python dashboard/gerar_hash.py
    python dashboard/gerar_hash.py "MinhaSenha@123"

Sem argumento, a senha é pedida sem aparecer na tela — assim ela não
fica registrada no histórico do terminal.
"""

from __future__ import annotations

import getpass
import secrets
import sys

import streamlit_authenticator as stauth


def main() -> int:
    if len(sys.argv) > 1:
        senha = sys.argv[1]
    else:
        senha = getpass.getpass("Senha: ")
        if senha != getpass.getpass("Confirme a senha: "):
            print("As senhas não conferem.", file=sys.stderr)
            return 1

    if not senha:
        print("Senha vazia.", file=sys.stderr)
        return 1

    print()
    print("Hash (campo `password` do usuário em config_auth.yaml):")
    print(f"  {stauth.Hasher.hash(senha)}")
    print()
    print("Chave aleatória, caso precise preencher `cookie.key`:")
    print(f"  {secrets.token_hex(32)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
