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

from dashboard.auth import (
    EXEMPLO_PATH,
    carregar_config,
    criar_authenticator,
    criar_token_api,
)
from backend.config import settings
from security.auth.jwt_handler import JWTHandler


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


class TestLimiteDeTentativas(unittest.TestCase):
    """
    O contador de tentativas falhas só é gravado se a lib receber o
    *caminho* do arquivo. Passando um dicionário, ele viveria em memória e
    seria zerado a cada rerun do Streamlit — o limite nunca acumularia.
    """

    def setUp(self):
        import shutil

        from dashboard.auth import CONFIG_PATH

        if not os.path.exists(CONFIG_PATH):
            self.skipTest("config_auth.yaml local ausente")

        self.caminho = _escrever("")
        shutil.copy(CONFIG_PATH, self.caminho)
        config = carregar_config(self.caminho)
        self.usuario = sorted(config["credentials"]["usernames"])[0]

    def tearDown(self):
        os.unlink(self.caminho)

    def _tentativas(self):
        config = carregar_config(self.caminho)
        return (
            config["credentials"]["usernames"][self.usuario]
            .get("failed_login_attempts", 0)
        )

    def test_authenticator_recebe_o_caminho_e_nao_um_dicionario(self):
        autenticador = criar_authenticator(self.caminho)
        self.assertEqual(autenticador.path, self.caminho)

    def test_tentativas_falhas_sobrevivem_ao_rerun(self):
        for esperado in (1, 2, 3):
            autenticador = criar_authenticator(self.caminho)  # como num rerun
            modelo = autenticador.authentication_controller.authentication_model
            modelo.check_credentials(self.usuario, "senha-errada")
            self.assertEqual(self._tentativas(), esperado)


class TestHashDeSenha(unittest.TestCase):
    def test_hash_confere_com_a_senha_e_rejeita_a_errada(self):
        hash_gerado = stauth.Hasher.hash("AgroRisk@2026")
        self.assertTrue(stauth.Hasher.check_pw("AgroRisk@2026", hash_gerado))
        self.assertFalse(stauth.Hasher.check_pw("senha-errada", hash_gerado))

    def test_hash_nao_guarda_a_senha_em_texto(self):
        hash_gerado = stauth.Hasher.hash("AgroRisk@2026")
        self.assertNotIn("AgroRisk", hash_gerado)


class TestTokenApiDoDashboard(unittest.TestCase):
    def test_gestor_recebe_token_com_identidade_da_sessao(self):
        token = criar_token_api(
            {"username": "gestor.teste", "papeis": ["gestor"]},
            papel_requerido="gestor",
        )
        payload = JWTHandler(settings.jwt_secret_key).validar_token(token)
        self.assertEqual(payload["sub"], "gestor.teste")
        self.assertEqual(payload["role"], "gestor")

    def test_operador_nao_recebe_token_de_reconhecimento(self):
        token = criar_token_api(
            {"username": "operador.teste", "papeis": ["operador"]},
            papel_requerido="gestor",
        )
        self.assertIsNone(token)

    def test_perfil_sem_acesso_ao_dashboard_nao_recebe_token_de_consulta(self):
        token = criar_token_api(
            {"username": "operador.teste", "papeis": ["operador"]}
        )
        self.assertIsNone(token)


if __name__ == "__main__":
    unittest.main()
