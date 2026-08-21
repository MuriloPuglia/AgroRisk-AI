# -*- coding: utf-8 -*-
"""
Setup guiado do AgroRisk-AI.

    python setup_projeto.py             # setup completo
    python setup_projeto.py --usuario   # so cadastrar/adicionar um usuario
    python setup_projeto.py --deps      # so instalar as dependencias
    python setup_projeto.py --testes    # so rodar os testes

O passo mais importante e o de acesso: ele cria o `dashboard/config_auth.yaml`
(que nao vai para o Git) com o hash bcrypt da senha, para voce conseguir
entrar no dashboard.
"""

from __future__ import annotations

import argparse
import getpass
import os
import re
import secrets
import subprocess
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
CONFIG_AUTH = os.path.join(RAIZ, "dashboard", "config_auth.yaml")
REQUIREMENTS = os.path.join(RAIZ, "requirements.txt")
MODELOS = [
    os.path.join(RAIZ, "models", "random_forest_agrorisk.pkl"),
    os.path.join(RAIZ, "models", "label_encoders.pkl"),
    os.path.join(RAIZ, "models", "scaler.pkl"),
]

PAPEIS = ("admin", "operador")
RE_USUARIO = re.compile(r"^[a-z][a-z0-9_.]{2,29}$")

CABECALHO_YAML = """# Credenciais de acesso ao dashboard AgroRisk-AI.
# Gerado por `python setup_projeto.py`.
#
# Este arquivo tem segredos e esta no .gitignore -- nao versione.
# Para adicionar outro usuario: python setup_projeto.py --usuario
"""


# --- Saida --------------------------------------------------------------------

def titulo(texto: str) -> None:
    print("\n" + "-" * 70)
    print(texto)
    print("-" * 70)


def ok(texto: str) -> None:
    print(f"  [ok] {texto}")


def aviso(texto: str) -> None:
    print(f"  [!]  {texto}")


def erro(texto: str) -> None:
    print(f"  [x]  {texto}", file=sys.stderr)


# --- Passo: dependencias ------------------------------------------------------

def instalar_dependencias() -> bool:
    titulo("1. Dependencias")

    if not os.path.exists(REQUIREMENTS):
        erro("requirements.txt nao encontrado.")
        return False

    print(f"  Instalando de {os.path.basename(REQUIREMENTS)}...\n")
    resultado = subprocess.run(
        [sys.executable, "-m", "pip", "install", "-r", REQUIREMENTS],
        cwd=RAIZ,
    )

    if resultado.returncode != 0:
        erro("A instalacao falhou. Veja o log do pip acima.")
        return False

    ok("Dependencias instaladas.")
    return True


# --- Passo: usuario de acesso -------------------------------------------------

def _perguntar(rotulo: str, padrao: str = "") -> str:
    sufixo = f" [{padrao}]" if padrao else ""
    resposta = input(f"  {rotulo}{sufixo}: ").strip()
    return resposta or padrao


def _pedir_usuario(existentes: set[str]) -> str | None:
    while True:
        nome = _perguntar("Usuario para login (ex.: danilo)").lower()

        if not nome:
            return None

        if not RE_USUARIO.match(nome):
            aviso(
                "Use de 3 a 30 caracteres: letras minusculas, numeros, "
                "ponto ou _, comecando por letra."
            )
            continue

        if nome in existentes:
            resposta = _perguntar(
                f"'{nome}' ja existe. Substituir a senha dele? (s/N)", "n"
            )
            if resposta.lower() not in ("s", "sim"):
                continue

        return nome


def _pedir_senha() -> str | None:
    """Pede a senha duas vezes e valida a forca com o modulo de seguranca."""
    from security.auth.password import PasswordHandler

    for _ in range(3):
        senha = getpass.getpass("  Senha (nao aparece na tela): ")

        if not senha:
            return None

        valida, mensagem = PasswordHandler.validar_forca_senha(senha)
        if not valida:
            aviso(mensagem)
            continue

        if senha != getpass.getpass("  Confirme a senha: "):
            aviso("As senhas nao conferem.")
            continue

        return senha

    erro("Tentativas esgotadas.")
    return None


def _pedir_papel() -> str:
    opcoes = "/".join(PAPEIS)
    while True:
        papel = _perguntar(f"Papel ({opcoes})", "operador").lower()
        if papel in PAPEIS:
            return papel
        aviso(f"Escolha um entre: {opcoes}.")


def carregar_config() -> dict:
    """Le o config existente ou monta um novo, ja com chave de cookie."""
    import yaml

    if os.path.exists(CONFIG_AUTH):
        with open(CONFIG_AUTH, encoding="utf-8") as fp:
            config = yaml.safe_load(fp) or {}
    else:
        config = {}

    config.setdefault("credentials", {}).setdefault("usernames", {})
    cookie = config.setdefault("cookie", {})
    cookie.setdefault("name", "agrorisk_auth")
    cookie.setdefault("expiry_days", 1)

    # Chave nova sempre que estiver ausente ou ainda com o placeholder.
    if not cookie.get("key") or str(cookie["key"]).startswith("COLE_AQUI"):
        cookie["key"] = secrets.token_hex(32)

    return config


def salvar_config(config: dict) -> None:
    import yaml

    os.makedirs(os.path.dirname(CONFIG_AUTH), exist_ok=True)
    with open(CONFIG_AUTH, "w", encoding="utf-8", newline="\n") as fp:
        fp.write(CABECALHO_YAML + "\n")
        yaml.safe_dump(config, fp, allow_unicode=True, sort_keys=False)


def configurar_usuario(titulo_passo: str = "2. Usuario de acesso ao dashboard") -> bool:
    titulo(titulo_passo)

    try:
        import yaml  # noqa: F401
        import streamlit_authenticator as stauth
    except ImportError:
        erro(
            "Dependencias ausentes. Rode antes:\n"
            "       python setup_projeto.py --deps"
        )
        return False

    if RAIZ not in sys.path:
        sys.path.insert(0, RAIZ)

    config = carregar_config()
    usuarios = config["credentials"]["usernames"]

    if usuarios:
        print(f"  Ja cadastrados: {', '.join(sorted(usuarios))}\n")
    else:
        print("  Nenhum usuario cadastrado ainda.\n")

    nome_usuario = _pedir_usuario(set(usuarios))
    if not nome_usuario:
        aviso("Cadastro cancelado.")
        return False

    primeiro = _perguntar("Nome", nome_usuario.capitalize())
    sobrenome = _perguntar("Sobrenome", "")
    email = _perguntar("E-mail", f"{nome_usuario}@agrorisk.local")
    papel = _pedir_papel()

    senha = _pedir_senha()
    if not senha:
        aviso("Cadastro cancelado.")
        return False

    usuarios[nome_usuario] = {
        "email": email,
        "first_name": primeiro,
        "last_name": sobrenome,
        "password": stauth.Hasher.hash(senha),
        "roles": [papel],
    }

    salvar_config(config)

    print()
    ok(f"Usuario '{nome_usuario}' ({papel}) gravado em dashboard/config_auth.yaml")
    ok("A senha virou hash bcrypt -- o texto puro nao fica em lugar nenhum.")
    return True


# --- Passo: modelo treinado ---------------------------------------------------

def conferir_modelo() -> bool:
    titulo("3. Modelo treinado")

    faltando = [os.path.basename(p) for p in MODELOS if not os.path.exists(p)]

    if faltando:
        aviso(f"Arquivos ausentes: {', '.join(faltando)}")
        aviso("Gere-os com: python python/modelo_ml.py")
        return False

    ok("Modelo, encoders e scaler encontrados.")
    return True


# --- Passo: testes ------------------------------------------------------------

def rodar_testes() -> bool:
    titulo("4. Testes")

    resultado = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests"],
        cwd=RAIZ,
    )

    if resultado.returncode != 0:
        erro("Ha testes falhando.")
        return False

    ok("Todos os testes passaram.")
    return True


# --- Orquestracao -------------------------------------------------------------

def como_rodar() -> None:
    titulo("Tudo pronto")
    print("  Suba o dashboard com:\n")
    print("      python -m streamlit run dashboard/app.py\n")
    print("  E entre com o usuario que voce acabou de cadastrar.\n")
    print("  Outros comandos uteis:")
    print("      python -m integracao --clima-real     # demo da integracao")
    print("      python setup_projeto.py --usuario     # adicionar outro usuario")
    print()


def main() -> int:
    parser = argparse.ArgumentParser(description="Setup guiado do AgroRisk-AI.")
    parser.add_argument("--deps", action="store_true",
                        help="so instalar as dependencias")
    parser.add_argument("--usuario", action="store_true",
                        help="so cadastrar ou adicionar um usuario de login")
    parser.add_argument("--testes", action="store_true",
                        help="so rodar os testes")
    args = parser.parse_args()

    if args.deps:
        return 0 if instalar_dependencias() else 1

    if args.usuario:
        return 0 if configurar_usuario("Cadastro de usuario") else 1

    if args.testes:
        return 0 if rodar_testes() else 1

    titulo("AgroRisk-AI -- setup do projeto")

    if not instalar_dependencias():
        return 1

    if not configurar_usuario():
        aviso("Voce pode cadastrar depois: python setup_projeto.py --usuario")

    conferir_modelo()
    rodar_testes()
    como_rodar()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
