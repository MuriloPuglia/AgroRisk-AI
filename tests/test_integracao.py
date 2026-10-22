# -*- coding: utf-8 -*-
"""Testes da camada de integração — sem rede na suíte padrão."""

from __future__ import annotations

import os
import sys
import unittest
from datetime import datetime, timedelta
from unittest.mock import MagicMock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from integracao.apis.base_client import APIException
from integracao.apis.open_meteo import OpenMeteoClient
from integracao.coletor import ColetorFontes
from integracao.contrato import FEATURES
from integracao.simuladores.iot_sensores import SimuladorIoT, simular_leitura_iot
from integracao.validadores.entrada import validar_operacao


def _payload_ok(**overrides):
    base = {
        "chuva_72h": 55.0,
        "umidade_solo": 62.0,
        "declividade": 8.0,
        "distancia_agua": 180.0,
        "temperatura": 28.0,
        "tipo_solo": "franco",
        "tipo_pneu": "padrao",
        "peso_equipamento": 10000,
        "hora_operacao": 12,
        "historico_atolamentos": 2,
        "equipamento": "Trator",
        "fonte_dados": "IOT",
    }
    base.update(overrides)
    return base


class TestSimulador(unittest.TestCase):
    def test_cenario_completo_tem_as_features_do_modelo(self):
        dados = SimuladorIoT(seed=42).simular_cenario_completo("critico")
        for campo in FEATURES:
            self.assertIn(campo, dados)
        self.assertEqual(dados["fonte_dados"], "IOT")
        self.assertEqual(dados["tipo_solo"], "argiloso")

    def test_atalho_do_dashboard_preenche_os_cards(self):
        leitura = simular_leitura_iot("seguro")
        for campo in ("umidade_solo", "temperatura", "chuva_72h",
                      "distancia_agua", "declividade", "timestamp"):
            self.assertIn(campo, leitura)

    def test_cenario_seguro_fica_longe_da_agua(self):
        dados = SimuladorIoT(seed=7).simular_cenario_completo("seguro")
        self.assertGreaterEqual(dados["distancia_agua"], 390)
        self.assertLessEqual(dados["chuva_72h"], 36)

    def test_sensor_solar(self):
        simulador = SimuladorIoT(seed=42)

        noite = simulador.ler_sensor_solar(22)
        meio_dia = simulador.ler_sensor_solar(12)

        self.assertEqual(noite, 0.0)
        self.assertGreater(meio_dia, 900.0)
        self.assertLessEqual(meio_dia, 1030.0)


class TestValidador(unittest.TestCase):
    def test_payload_valido(self):
        resultado = validar_operacao(_payload_ok())
        self.assertTrue(resultado.valido)
        self.assertEqual(resultado.erros, [])

    def test_rejeita_chuva_negativa(self):
        resultado = validar_operacao(_payload_ok(chuva_72h=-10))
        self.assertFalse(resultado.valido)
        self.assertTrue(any("chuva_72h" in e for e in resultado.erros))

    def test_rejeita_enum_desconhecido(self):
        resultado = validar_operacao(_payload_ok(tipo_solo="latossolo"))
        self.assertFalse(resultado.valido)

    def test_aviso_solo_arenoso_encharcado(self):
        resultado = validar_operacao(
            _payload_ok(tipo_solo="arenoso", umidade_solo=85, chuva_72h=20)
        )
        self.assertTrue(resultado.valido)
        self.assertTrue(any("arenoso" in a.lower() for a in resultado.avisos))

    def test_campo_faltando(self):
        dados = _payload_ok()
        del dados["declividade"]
        resultado = validar_operacao(dados)
        self.assertFalse(resultado.valido)


class TestOpenMeteo(unittest.TestCase):
    def test_soma_chuva_das_ultimas_72h(self):
        agora = datetime.now().replace(minute=0, second=0, microsecond=0)
        times = [(agora - timedelta(hours=71 - i)).strftime("%Y-%m-%dT%H:%M")
                 for i in range(72)]
        hourly = {"time": times, "precipitation": [1.0] * 72}
        total = OpenMeteoClient._somar_chuva_72h(hourly)
        self.assertEqual(total, 72.0)

    def test_normaliza_resposta_da_api(self):
        client = OpenMeteoClient()
        bruto = {
            "current": {
                "temperature_2m": 27.4,
                "relative_humidity_2m": 81,
                "precipitation": 0.2,
                "time": "2026-08-20T19:00",
            },
            "hourly": {
                "time": ["2026-08-20T18:00", "2026-08-20T19:00"],
                "precipitation": [1.5, 0.5],
            },
        }
        normalizado = client._normalizar_resposta(bruto, -22.9, -47.0)
        self.assertEqual(normalizado["temperatura"], 27.4)
        self.assertEqual(normalizado["fonte"], "open-meteo")
        self.assertIn("chuva_72h", normalizado)


class TestColetor(unittest.TestCase):
    def test_payload_backend_tem_fonte_iot(self):
        coleta = ColetorFontes().coletar(cenario="moderado")
        self.assertTrue(coleta.validacao.valido)
        payload = coleta.para_backend()
        for campo in FEATURES:
            self.assertIn(campo, payload)
        self.assertEqual(payload["fonte_dados"], "IOT")

    def test_clima_real_com_fallback_quando_api_cai(self):
        clima = MagicMock()
        clima.obter_dados_localizacao.side_effect = APIException("timeout")
        coleta = ColetorFontes(clima=clima).coletar(
            cenario="seguro", usar_clima_real=True
        )
        self.assertTrue(coleta.validacao.valido)
        self.assertEqual(coleta.metadata["origem_clima"], "simulador_fallback")
        self.assertEqual(coleta.metadata["fonte_dados"], "IOT")
        self.assertTrue(any("Open-Meteo" in a for a in coleta.validacao.avisos))

    def test_clima_real_sobrescreve_chuva_e_temperatura(self):
        clima = MagicMock()
        clima.obter_dados_localizacao.return_value = {
            "chuva_72h": 12.3,
            "temperatura": 26.1,
            "umidade_relativa": 70,
        }
        coleta = ColetorFontes(clima=clima).coletar(
            cenario="critico", usar_clima_real=True
        )
        self.assertEqual(coleta.operacao["chuva_72h"], 12.3)
        self.assertEqual(coleta.operacao["temperatura"], 26.1)
        self.assertEqual(coleta.para_backend()["fonte_dados"], "API")


class TestEstruturaPrompt(unittest.TestCase):
    def test_inmet_desligado_por_padrao(self):
        from integracao.apis.inmet import InmetClient

        client = InmetClient()
        self.assertFalse(client.habilitado)
        with self.assertRaises(APIException):
            client.obter_dados_estacao("A101", "2026-08-20")

    def test_cache_ttl(self):
        from integracao.cache.cache_manager import CacheManager

        cache = CacheManager(ttl_minutes=10)
        chave = CacheManager.chave("https://api.exemplo/v1", {"q": 1})
        cache.set(chave, {"ok": True})
        self.assertEqual(cache.get(chave), {"ok": True})

    def test_resolver_gleba_catalogo(self):
        from integracao.contrato import resolver_gleba

        gleba = resolver_gleba("Sorriso/MT")
        self.assertEqual(gleba["cidade"], "Sorriso")
        self.assertEqual(gleba["estado"], "MT")
        self.assertLess(gleba["latitude"], 0)

    def test_config_yaml(self):
        from integracao.config import carregar_fontes

        cfg = carregar_fontes()
        self.assertTrue(cfg["open_meteo"]["habilitado"])
        self.assertFalse(cfg["inmet"]["habilitado"])
        self.assertEqual(cfg["gleba_padrao"]["cidade"], "Campinas")

    def test_unificador_cadastro_vence_clima(self):
        from integracao.normalizacao.unificador import unificar

        iot = _payload_ok(chuva_72h=80, temperatura=30)
        clima = {"chuva_72h": 10.0, "temperatura": 22.0, "fonte": "open-meteo"}
        unido = unificar(iot=iot, clima=clima, cadastro={"chuva_72h": 5.0})
        self.assertEqual(unido["chuva_72h"], 5.0)
        self.assertEqual(unido["temperatura"], 22.0)


# Faixas dos sliders em dashboard/views/previsao.py — se o simulador estourar, o Streamlit quebra.
_SLIDERS_DASHBOARD = {
    "chuva_72h": (0, 100),
    "umidade_solo": (0, 100),
    "distancia_agua": (5, 1000),
    "declividade": (0, 20),
    "temperatura": (10, 45),
}
_CARDS_DASHBOARD = (
    "umidade_solo",
    "temperatura",
    "chuva_72h",
    "distancia_agua",
    "declividade",
    "timestamp",
)


class TestContratoDashboard(unittest.TestCase):
    """Garante que o payload cabe no formulário Streamlit sem StreamException."""

    def test_leitura_iot_preenche_cards_e_sliders(self):
        for cenario in ("critico", "moderado", "seguro", "aleatorio"):
            with self.subTest(cenario=cenario):
                leitura = simular_leitura_iot(cenario)
                for campo in _CARDS_DASHBOARD:
                    self.assertIn(campo, leitura, f"{cenario}: falta {campo}")
                for campo, (minimo, maximo) in _SLIDERS_DASHBOARD.items():
                    valor = int(leitura[campo])
                    self.assertGreaterEqual(valor, minimo, f"{cenario}: {campo}={valor}")
                    self.assertLessEqual(valor, maximo, f"{cenario}: {campo}={valor}")

    def test_payload_backend_tem_as_chaves_do_formulario(self):
        coleta = ColetorFontes().coletar(cenario="moderado")
        self.assertTrue(coleta.validacao.valido)
        payload = coleta.para_backend()
        for campo in FEATURES:
            self.assertIn(campo, payload)
        self.assertIn(payload["equipamento"], ("Trator", "Colheitadeira", "Pulverizador"))
        self.assertIn(payload["tipo_solo"], ("argiloso", "franco", "arenoso"))
        self.assertIn(payload["tipo_pneu"], ("padrao", "esteira", "alta_flutuacao"))


if __name__ == "__main__":
    unittest.main()
