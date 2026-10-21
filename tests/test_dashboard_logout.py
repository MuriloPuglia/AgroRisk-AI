# -*- coding: utf-8 -*-
"""Testes do botão "Sair" do dashboard."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from streamlit.testing.v1 import AppTest

CONFIG_TESTE = (
    "credentials:\n"
    "  usernames:\n"
    "    joao:\n"
    "      email: joao@teste.local\n"
    "      first_name: Joao\n"
    "      last_name: Silva\n"
    "      password: hash\n"
    "      roles:\n"
    "        - admin\n"
    "cookie:\n"
    "  name: teste_logout\n"
    "  key: chave\n"
    "  expiry_days: 1\n"
)


def _pagina_logada(raiz: str, config: str) -> None:
    """Página mínima: usuário já autenticado e a sidebar com o botão Sair."""
    import sys

    import streamlit as st

    sys.path.insert(0, raiz)

    from dashboard.auth import criar_authenticator, render_usuario_sidebar

    if "iniciado" not in st.session_state:
        st.session_state.update(
            iniciado=True,
            authentication_status=True,
            username="joao",
            name="Joao Silva",
            email="joao@teste.local",
            roles=["admin"],
            logout=False,
        )

    authenticator = criar_authenticator(config)
    render_usuario_sidebar(
        authenticator,
        {
            "username": "joao",
            "nome": "Joao Silva",
            "email": "joao@teste.local",
            "papeis": ["admin"],
        },
    )
    st.write("conteudo logado")


class TestBotaoSair(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.NamedTemporaryFile(
            "w", suffix=".yaml", delete=False, encoding="utf-8"
        )
        tmp.write(CONFIG_TESTE)
        tmp.close()
        self.config = tmp.name
        self.addCleanup(os.unlink, self.config)

    def _abrir(self) -> AppTest:
        return AppTest.from_function(
            _pagina_logada,
            kwargs={"raiz": ROOT, "config": self.config},
            default_timeout=30,
        ).run()

    def test_pagina_abre_logada_com_botao_sair(self):
        at = self._abrir()
        self.assertFalse(at.exception)
        self.assertTrue(at.session_state["authentication_status"])
        self.assertEqual([b.label for b in at.sidebar.button], ["Sair"])

    def test_clicar_em_sair_encerra_a_sessao(self):
        at = self._abrir()

        at.sidebar.button[0].click().run()

        self.assertFalse(at.exception)
        self.assertFalse(at.session_state["authentication_status"])
        self.assertIsNone(at.session_state["username"])


if __name__ == "__main__":
    unittest.main()
