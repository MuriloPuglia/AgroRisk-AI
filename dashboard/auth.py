# -*- coding: utf-8 -*-
"""
Autenticação do dashboard AgroRisk-AI.

Usa `streamlit-authenticator`: senhas com hash bcrypt e sessão mantida
em cookie assinado — o usuário continua logado depois de um F5.

As credenciais ficam em `dashboard/config_auth.yaml`, que **não** vai para
o repositório. Crie o seu com `python setup_projeto.py --usuario`.

Atenção: a lib reescreve esse arquivo para registrar as tentativas falhas,
e a reescrita descarta comentários. Não guarde anotações nele.
"""

from __future__ import annotations

import os
from typing import Any, Dict

import streamlit as st
import streamlit_authenticator as stauth
import yaml
from yaml.loader import SafeLoader

AQUI = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(AQUI, "config_auth.yaml")
EXEMPLO_PATH = os.path.join(AQUI, "config_auth.example.yaml")

MAX_TENTATIVAS = 5


def carregar_config(caminho: str | None = None) -> Dict[str, Any]:
    """Lê o YAML de credenciais e valida a estrutura mínima."""
    arquivo = caminho or CONFIG_PATH

    if not os.path.exists(arquivo):
        raise FileNotFoundError(
            f"Arquivo de credenciais não encontrado: {arquivo}\n"
            f"Copie {os.path.basename(EXEMPLO_PATH)} para "
            f"{os.path.basename(arquivo)} e defina os usuários."
        )

    with open(arquivo, encoding="utf-8") as fp:
        config = yaml.load(fp, Loader=SafeLoader)

    if not config or "credentials" not in config or "cookie" not in config:
        raise ValueError(
            f"{os.path.basename(arquivo)} precisa das seções "
            "`credentials` e `cookie`."
        )

    return config


def criar_authenticator(caminho: str | None = None) -> stauth.Authenticate:
    """
    Monta o objeto de autenticação.

    Passamos o *caminho* do arquivo, e não o dicionário de credenciais, de
    propósito: só com o caminho a lib persiste o contador de tentativas
    falhas no YAML. Como o Streamlit reexecuta o script inteiro a cada
    interação, um dicionário em memória seria recriado a cada tentativa e
    o limite de `MAX_TENTATIVAS` nunca chegaria a acumular.
    """
    arquivo = caminho or CONFIG_PATH
    cookie = carregar_config(arquivo)["cookie"]

    return stauth.Authenticate(
        arquivo,
        cookie["name"],
        cookie["key"],
        cookie.get("expiry_days", 1),
    )


def exigir_login() -> tuple[stauth.Authenticate, Dict[str, Any]]:
    """
    Bloqueia o script até o usuário autenticar.

    Renderiza o formulário de login e interrompe a execução (`st.stop()`)
    enquanto a autenticação não for bem-sucedida. Só retorna para quem
    passou pelo login.

    Returns:
        Tupla com o authenticator (necessário para o botão de logout) e
        os dados do usuário logado.
    """
    try:
        authenticator = criar_authenticator()
    except (FileNotFoundError, ValueError) as erro:
        st.error(f"Configuração de acesso inválida.\n\n{erro}")
        st.stop()

    authenticator.login(
        location="main",
        max_login_attempts=MAX_TENTATIVAS,
        clear_on_submit=True,
        fields={
            "Form name": "AgroRisk-AI · Acesso",
            "Username": "Usuário",
            "Password": "Senha",
            "Login": "Entrar",
        },
    )

    status = st.session_state.get("authentication_status")

    if status is False:
        st.error("Usuário ou senha incorretos.")
        st.stop()

    if status is None:
        st.info("Informe suas credenciais para acessar o dashboard.")
        st.stop()

    return authenticator, {
        "username": st.session_state.get("username"),
        "nome": st.session_state.get("name"),
        "email": st.session_state.get("email"),
        "papeis": st.session_state.get("roles") or [],
    }


def render_usuario_sidebar(
    authenticator: stauth.Authenticate,
    usuario: Dict[str, Any],
) -> None:
    """Mostra o usuário logado e o botão de sair na barra lateral."""
    papeis = ", ".join(usuario["papeis"]) if usuario["papeis"] else "sem papel"

    st.sidebar.markdown(f"**{usuario['nome']}**")
    st.sidebar.caption(f"{usuario['username']} · {papeis}")
    authenticator.logout("Sair", location="sidebar", use_container_width=True)
