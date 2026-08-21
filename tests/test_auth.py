# -*- coding: utf-8 -*-
"""Testes da configuração de acesso do dashboard."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import streamlit_authenticator as stauth

from dashboard.auth import EXEMPLO_PATH, carregar_config


def _escrever(conteudo: str) -> str:
    tmp = tempfile.NamedTemporaryFile(
        "w", suffix=".yaml", delete=False, encoding="utf-8"
    )
    tmp.write(conteudo)
    tmp.close()
    return tmp.name


class TestCarregarConfig(unittest.TestCase):
    def test_arquivo_inexistente_da_erro_explicativo(self):
        with self.assertRaises(FileNotFoundError) as ctx:
            carregar_config("/caminho/que/nao/existe.yaml")
        self.assertIn("config_auth.example.yaml", str(ctx.exception))

    def test_yaml_sem_as_secoes_obrigatorias(self):
        caminho = _escrever("outra_coisa:\n  a: 1\n")
        try:
            with self.assertRaises(ValueError):
                carregar_config(caminho)
        finally:
            os.unlink(caminho)

    def test_config_valida_carrega(self):
        caminho = _escrever(
            "credentials:\n"
            "  usernames:\n"
            "    joao:\n"
            "      email: joao@teste.local\n"
            "      first_name: Joao\n"
            "      last_name: Silva\n"
            "      password: hash\n"
            "cookie:\n"
            "  name: teste\n"
            "  key: chave\n"
            "  expiry_days: 1\n"
        )
        try:
            config = carregar_config(caminho)
            self.assertIn("joao", config["credentials"]["usernames"])
            self.assertEqual(config["cookie"]["name"], "teste")
        finally:
            os.unlink(caminho)


class TestExemploVersionado(unittest.TestCase):
    """O molde do repositório não pode conter segredo de verdade."""

    def test_exemplo_existe_e_tem_a_estrutura_certa(self):
        config = carregar_config(EXEMPLO_PATH)
        self.assertIn("usernames", config["credentials"])
        self.assertIn("key", config["cookie"])

    def test_exemplo_nao_tem_hash_nem_chave_real(self):
        config = carregar_config(EXEMPLO_PATH)
        for dados in config["credentials"]["usernames"].values():
            self.assertFalse(
                stauth.Hasher.is_hash(dados["password"]),
                "o arquivo de exemplo não pode conter hash de senha real",
            )
        self.assertTrue(str(config["cookie"]["key"]).startswith("COLE_AQUI"))


class TestHashDeSenha(unittest.TestCase):
    def test_hash_confere_com_a_senha_e_rejeita_a_errada(self):
        hash_gerado = stauth.Hasher.hash("AgroRisk@2026")
        self.assertTrue(stauth.Hasher.check_pw("AgroRisk@2026", hash_gerado))
        self.assertFalse(stauth.Hasher.check_pw("senha-errada", hash_gerado))

    def test_hash_nao_guarda_a_senha_em_texto(self):
        hash_gerado = stauth.Hasher.hash("AgroRisk@2026")
        self.assertNotIn("AgroRisk", hash_gerado)


if __name__ == "__main__":
    unittest.main()
