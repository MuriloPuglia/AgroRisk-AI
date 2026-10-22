# -*- coding: utf-8 -*-
"""Testes do menu por perfil e do portão de login do dashboard."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from streamlit.testing.v1 import AppTest

from dashboard.auth import CONFIG_PATH
from dashboard.navegacao import VIEWS, menu_do_perfil, url_paths

APP = os.path.join(ROOT, "dashboard", "app.py")


def _titulos(papeis):
    return {grupo: [titulo for _, titulo, _ in paginas] for grupo, paginas in menu_do_perfil(papeis).items()}


class TestMenuPorPerfil(unittest.TestCase):
    def test_admin_ve_todas_as_paginas(self):
        menu = _titulos(["admin"])
        self.assertEqual(list(menu), ["Operação", "Análise", "Sistema"])
        self.assertEqual(sum(len(p) for p in menu.values()), 9)

    def test_operador_so_faz_previsao(self):
        self.assertEqual(_titulos(["operador"]), {"Operação": ["Previsão de risco"]})

    def test_analista_nao_preve_nem_administra(self):
        menu = _titulos(["analista"])
        self.assertNotIn("Sistema", menu)
        self.assertNotIn("Previsão de risco", menu["Operação"])
        self.assertIn("Alertas", menu["Operação"])

    def test_gestor_nao_ve_o_grupo_sistema(self):
        menu = _titulos(["gestor"])
        self.assertNotIn("Sistema", menu)
        self.assertIn("Previsão de risco", menu["Operação"])

    def test_papel_desconhecido_nao_ve_nada(self):
        self.assertEqual(menu_do_perfil(["fazendeiro"]), {})

    def test_cada_pagina_do_menu_existe_em_views(self):
        for caminho in url_paths():
            self.assertTrue(os.path.exists(os.path.join(VIEWS, f"{caminho}.py")), caminho)


class TestPortaoDeLogin(unittest.TestCase):
    def test_sem_login_so_existe_a_tela_de_entrada(self):
        at = AppTest.from_file(APP, default_timeout=60).run()

        self.assertFalse(at.exception)
        self.assertFalse(at.session_state["authentication_status"]
                         if "authentication_status" in at.session_state else False)
        self.assertNotIn("usuario", at.session_state)
        self.assertEqual(len(at.sidebar.button), 0, "sem login não pode haver botão Sair nem menu")
        if os.path.exists(CONFIG_PATH):
            self.assertEqual([t.label for t in at.text_input], ["Usuário", "Senha"])
        else:
            self.assertTrue(at.error, "sem config_auth.yaml a tela de entrada explica o problema")

    @unittest.skipUnless(os.path.exists(CONFIG_PATH), "config_auth.yaml local ausente")
    def test_operador_logado_abre_a_previsao(self):
        at = AppTest.from_file(APP, default_timeout=120)
        at.session_state["authentication_status"] = True
        at.session_state["username"] = "operador"
        at.session_state["name"] = "Operador Campo"
        at.session_state["email"] = "operador@agrorisk.local"
        at.session_state["roles"] = ["operador"]
        at.session_state["logout"] = False
        at.run()

        self.assertFalse(at.exception)
        self.assertEqual(at.title[0].value, "Previsão de risco de atolamento")
        self.assertEqual([b.label for b in at.sidebar.button], ["Sair"])


if __name__ == "__main__":
    unittest.main()
