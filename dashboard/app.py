# -*- coding: utf-8 -*-
"""
app.py — AgroRisk-AI Dashboard
-------------------------------
Ponto de entrada do dashboard. Não desenha telas: aplica o tema, exige
login e monta o menu lateral só com as páginas que o perfil pode abrir.
As telas ficam em `dashboard/views/`.

Executar com (a partir da raiz do projeto, para ler .streamlit/config.toml):
  python -m streamlit run dashboard/app.py
"""

import os
import sys
import warnings

warnings.filterwarnings("ignore")

import streamlit as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from dashboard import ui
from dashboard.auth import autenticar, render_usuario_sidebar, tela_login
from dashboard.navegacao import VIEWS, menu_do_perfil, url_paths


def paginas_do_perfil(papeis: list[str]) -> dict[str, list]:
    """Menu filtrado pelo RBAC, como objetos st.Page."""
    return {
        grupo: [
            st.Page(os.path.join(VIEWS, arquivo), title=titulo, icon=f":material/{icone}:")
            for arquivo, titulo, icone in paginas
        ]
        for grupo, paginas in menu_do_perfil(papeis).items()
    }


st.set_page_config(
    page_title="AgroRisk-AI",
    page_icon=ui.LOGO_ICONE,
    layout="wide",
    initial_sidebar_state="expanded",
)
ui.aplicar_estilo()

authenticator, usuario = autenticar()

if usuario is None:
    # Sem login não existe menu: toda página leva à tela de entrada. Os
    # endereços das páginas também apontam para ela, para que um link direto
    # (ex.: /alertas) peça login e, depois dele, abra a página pedida.
    def entrar():
        tela_login(authenticator)

    entradas = [st.Page(entrar, title="Entrar", icon=":material/login:", url_path="entrar", default=True)]
    entradas += [st.Page(entrar, title="Entrar", url_path=caminho) for caminho in url_paths()]
    st.navigation(entradas, position="hidden").run()
    st.stop()

st.session_state["usuario"] = usuario

menu = paginas_do_perfil(usuario["papeis"])
st.logo(ui.LOGO, icon_image=ui.LOGO_ICONE, size="large")

if not menu:
    def sem_acesso():
        ui.cabecalho("Sem páginas para o seu perfil")
        st.info(
            "Seu usuário entrou, mas o perfil dele não dá acesso a nenhuma tela. "
            "Peça ao administrador para revisar o seu papel.",
            icon=":material/lock_person:",
        )

    pagina = st.navigation([st.Page(sem_acesso, title="Sem acesso", url_path="sem-acesso")])
else:
    pagina = st.navigation(menu, position="sidebar")

render_usuario_sidebar(authenticator, usuario)
pagina.run()
