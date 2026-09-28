# -*- coding: utf-8 -*-
"""Testes do backend: predição, persistência, caso de uso, exceções e relatórios."""

import os
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import oracledb
from fastapi.testclient import TestClient

import backend.main as api
from backend.config import settings
from backend.excecoes import ModeloIndisponivelError
from backend.models.request import OperacaoAgricolaRequest
from backend.services.historico_local import HistoricoLocal
from backend.services.persistencia import (
    BancoEmPausaError,
    BancoNaoConfiguradoError,
    ServicoPersistencia,
)
from backend.services.predicao import ServicoPredicao
from backend.services.relatorios import ServicoRelatorios
from backend.usecases.prever_risco import PreverRisco
from security.auth.jwt_handler import JWTHandler

BAIXO_RISCO = {
    "equipamento": "Trator", "peso_equipamento": 8000, "tipo_pneu": "alta_flutuacao",
    "chuva_72h": 5, "temperatura": 25, "tipo_solo": "arenoso", "umidade_solo": 25,
    "declividade": 2, "distancia_agua": 1500, "hora_operacao": 9, "historico_atolamentos": 0,
}
ALTO_RISCO = {
    "equipamento": "Colheitadeira", "peso_equipamento": 14500, "tipo_pneu": "padrao",
    "chuva_72h": 140, "temperatura": 28, "tipo_solo": "argiloso", "umidade_solo": 95,
    "declividade": 25, "distancia_agua": 20, "hora_operacao": 14, "historico_atolamentos": 8,
}
CREDENCIAIS_ORACLE = {"oracle_user": "u", "oracle_password": "p", "oracle_dsn": "db:1521/XE"}


def _entrada(**campos):
    return OperacaoAgricolaRequest(**{**BAIXO_RISCO, **campos})


def _cabecalho(perfil):
    token = JWTHandler(secret_key=settings.jwt_secret_key).criar_access_token(
        {"sub": f"usr_{perfil}", "role": perfil}
    )
    return {"Authorization": f"Bearer {token}"}


class TestServicoPredicao(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.servico = ServicoPredicao()

    def test_condicoes_favoraveis_geram_risco_baixo(self):
        previsao = self.servico.prever(_entrada())
        self.assertEqual(previsao.nivel_risco, "BAIXO")
        self.assertIn("liberada", previsao.recomendacao)

    def test_condicoes_criticas_geram_risco_alto(self):
        previsao = self.servico.prever(OperacaoAgricolaRequest(**ALTO_RISCO))
        self.assertEqual(previsao.nivel_risco, "ALTO")
        self.assertIn("Não realizar", previsao.recomendacao)

    def test_probabilidades_somam_100_e_score_fica_entre_0_e_100(self):
        previsao = self.servico.prever(OperacaoAgricolaRequest(**ALTO_RISCO))
        soma = previsao.probabilidade_baixo + previsao.probabilidade_medio + previsao.probabilidade_alto
        self.assertAlmostEqual(soma, 100, delta=0.1)
        self.assertGreaterEqual(previsao.score, 0)
        self.assertLessEqual(previsao.score, 100)

    def test_fatores_principais_nos_limites(self):
        previsao = self.servico.prever(_entrada(
            umidade_solo=70, chuva_72h=50, declividade=10, distancia_agua=200, historico_atolamentos=1,
        ))
        self.assertEqual(len(previsao.fatores_principais), 5)

    def test_sem_fatores_quando_abaixo_dos_limites(self):
        previsao = self.servico.prever(_entrada(umidade_solo=69.9, chuva_72h=49.9, declividade=9.9, distancia_agua=200.1))
        self.assertEqual(previsao.fatores_principais, [])

    def test_modelo_ausente_gera_erro_de_indisponibilidade(self):
        with patch.object(settings, "model_path", Path("nao_existe.pkl")):
            servico = ServicoPredicao()
            self.assertFalse(servico.disponivel)
            with self.assertRaises(ModeloIndisponivelError):
                servico.prever(_entrada())

    def test_entrada_fora_dos_limites_fisicos_e_rejeitada(self):
        for campo, valor in [("umidade_solo", 101), ("declividade", -1), ("hora_operacao", 23), ("equipamento", "Drone")]:
            with self.subTest(campo=campo), self.assertRaises(ValueError):
                _entrada(**{campo: valor})


@patch("backend.services.persistencia.time.sleep")
@patch("backend.services.persistencia.oracledb.connect")
class TestServicoPersistencia(unittest.TestCase):

    def setUp(self):
        self.credenciais = patch.multiple(settings, **CREDENCIAIS_ORACLE)
        self.credenciais.start()
        self.addCleanup(self.credenciais.stop)
        self.previsao = ServicoPredicao().prever(_entrada())

    def test_salvar_operacao_grava_regiao_e_faz_commit(self, connect, _sleep):
        conexao = connect.return_value
        conexao.cursor.return_value.var.return_value.getvalue.return_value = [42]

        operacao_id = ServicoPersistencia().salvar_operacao(_entrada(regiao="Sorriso/MT"), self.previsao)

        self.assertEqual(operacao_id, "42")
        parametros = conexao.cursor.return_value.execute.call_args_list[0].args[1]
        self.assertEqual(parametros["regiao"], "Sorriso/MT")
        conexao.commit.assert_called_once()
        conexao.close.assert_called_once()

    def test_falha_no_insert_faz_rollback_e_fecha_conexao(self, connect, _sleep):
        conexao = connect.return_value
        conexao.cursor.return_value.execute.side_effect = oracledb.DatabaseError("ORA-00001")

        with self.assertRaises(oracledb.DatabaseError):
            ServicoPersistencia().salvar_operacao(_entrada(), self.previsao)

        conexao.rollback.assert_called_once()
        conexao.commit.assert_not_called()
        conexao.close.assert_called_once()

    def test_sem_credenciais_falha_sem_tentar_conectar(self, connect, _sleep):
        with patch.object(settings, "oracle_dsn", None):
            with self.assertRaises(BancoNaoConfiguradoError):
                ServicoPersistencia().salvar_operacao(_entrada(), self.previsao)
        connect.assert_not_called()

    def test_retry_reconecta_apos_falhas_transitorias(self, connect, sleep):
        connect.side_effect = [oracledb.OperationalError("down"), oracledb.OperationalError("down"), MagicMock()]

        ServicoPersistencia(tentativas=3)._conectar()

        self.assertEqual(connect.call_count, 3)
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [0.5, 1.0])

    def test_apos_esgotar_tentativas_entra_em_pausa(self, connect, _sleep):
        connect.side_effect = oracledb.OperationalError("down")
        servico = ServicoPersistencia(tentativas=2)

        with self.assertRaises(oracledb.OperationalError):
            servico._conectar()
        with self.assertRaises(BancoEmPausaError):
            servico._conectar()
        self.assertEqual(connect.call_count, 2)

    def test_consultar_view_aceita_somente_views_da_whitelist(self, connect, _sleep):
        with self.assertRaises(ValueError):
            ServicoPersistencia().consultar_view("USUARIOS")
        connect.assert_not_called()

    def test_consultar_view_devolve_linhas_com_colunas_minusculas(self, connect, _sleep):
        cursor = connect.return_value.cursor.return_value.__enter__.return_value
        cursor.description = [("EQUIPAMENTO",), ("TOTAL_OPERACOES",)]
        cursor.fetchall.return_value = [("Trator", 7)]

        linhas = ServicoPersistencia().consultar_view("VW_RISCO_POR_EQUIPAMENTO")

        self.assertEqual(linhas, [{"equipamento": "Trator", "total_operacoes": 7}])

    def test_listar_alertas_retorna_chave_primaria_do_alerta(self, connect, _sleep):
        cursor = connect.return_value.cursor.return_value
        cursor.description = [("ID_ALERTA",), ("ID_OPERACAO",), ("NIVEL_RISCO",)]
        cursor.fetchall.return_value = [(900, 42, "ALTO")]

        alertas = ServicoPersistencia().listar_alertas("ALTO", 20)

        self.assertEqual(alertas, [{"id_alerta": 900, "id_operacao": 42, "nivel_risco": "ALTO"}])
        parametros = cursor.execute.call_args.args[1]
        self.assertEqual(parametros, {"nivel_risco": "ALTO", "limite": 20})
        self.assertIn("a.ID_ALERTA", cursor.execute.call_args.args[0])

    def test_reconhecer_alerta_atualiza_somente_id_recebido_e_usa_systimestamp(self, connect, _sleep):
        conexao = connect.return_value
        cursor = conexao.cursor.return_value
        cursor.rowcount = 1
        cursor.description = [("ID_ALERTA",), ("RECONHECIDO_POR",), ("RECONHECIDO_EM",)]
        cursor.fetchone.return_value = (900, "usr_gestor", datetime(2026, 9, 27, 10, 45))

        alerta = ServicoPersistencia().reconhecer_alerta(900, "usr_gestor")

        self.assertEqual(alerta["id_alerta"], 900)
        self.assertEqual(alerta["reconhecido_por"], "usr_gestor")
        sql_update, parametros = cursor.execute.call_args_list[0].args
        self.assertIn("WHERE ID_ALERTA = :id_alerta", sql_update)
        self.assertIn("RECONHECIDO_EM IS NULL", sql_update)
        self.assertIn("SYSTIMESTAMP", sql_update)
        self.assertEqual(parametros, {"usuario_id": "usr_gestor", "id_alerta": 900})
        conexao.commit.assert_called_once()

    def test_reconhecer_alerta_repetido_nao_sobrescreve_e_id_inexistente_retorna_none(self, connect, _sleep):
        conexao = connect.return_value
        cursor = conexao.cursor.return_value
        cursor.rowcount = 0
        cursor.description = [("ID_ALERTA",), ("RECONHECIDO_POR",), ("RECONHECIDO_EM",)]
        cursor.fetchone.return_value = (900, "primeiro_gestor", datetime(2026, 9, 27, 10, 45))

        alerta = ServicoPersistencia().reconhecer_alerta(900, "outro_gestor")

        self.assertEqual(alerta["reconhecido_por"], "primeiro_gestor")
        conexao.rollback.assert_called_once()
        conexao.commit.assert_not_called()

        cursor.fetchone.return_value = None
        self.assertIsNone(ServicoPersistencia().reconhecer_alerta(901, "usr_gestor"))


class TestCasoDeUsoPreverRisco(unittest.TestCase):

    def setUp(self):
        self.predicao = MagicMock()
        self.predicao.prever.return_value = ServicoPredicao().prever(_entrada())
        self.persistencia = MagicMock()
        self.historico = MagicMock()
        self.auditoria = MagicMock()
        self.caso_de_uso = PreverRisco(self.predicao, self.persistencia, self.historico, self.auditoria)

    def test_com_oracle_disponivel_nao_usa_historico_local(self):
        self.persistencia.salvar_operacao.return_value = "10"

        resultado = self.caso_de_uso.executar(_entrada(), "usr_1", "127.0.0.1", "/risco")

        self.assertEqual(resultado.operacao_id, "10")
        self.assertTrue(resultado.persistido_no_oracle)
        self.historico.registrar.assert_not_called()

    def test_com_oracle_offline_registra_no_historico_e_audita(self):
        self.persistencia.salvar_operacao.side_effect = BancoNaoConfiguradoError()

        resultado = self.caso_de_uso.executar(_entrada(regiao="Sorriso/MT"), "usr_1", "127.0.0.1", "/risco")

        self.assertTrue(resultado.operacao_id.startswith("SIM-"))
        self.assertFalse(resultado.persistido_no_oracle)
        self.historico.registrar.assert_called_once()
        detalhes = self.auditoria.registrar_evento.call_args.kwargs["detalhes"]
        self.assertEqual(detalhes["regiao"], "Sorriso/MT")
        self.assertFalse(detalhes["persistido_no_oracle"])

    def test_falha_no_historico_local_nao_derruba_a_previsao(self):
        self.persistencia.salvar_operacao.side_effect = BancoNaoConfiguradoError()
        self.historico.registrar.side_effect = PermissionError("somente leitura")

        resultado = self.caso_de_uso.executar(_entrada(), None, None, "/risco")

        self.assertEqual(resultado.previsao.nivel_risco, "BAIXO")


class _TestComApi(unittest.TestCase):
    """Isola o histórico local da API em uma pasta temporária."""

    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        historico = patch.object(api.historico_local, "caminho", Path(pasta.name) / "historico.csv")
        historico.start()
        self.addCleanup(historico.stop)
        self.client = TestClient(api.app, raise_server_exceptions=False)


class TestTratamentoGlobalDeExcecoes(_TestComApi):

    def test_entrada_invalida_retorna_422_estruturado(self):
        resposta = self.client.post("/risco", json={**BAIXO_RISCO, "umidade_solo": 150}, headers=_cabecalho("operador"))

        self.assertEqual(resposta.status_code, 422)
        corpo = resposta.json()
        self.assertFalse(corpo["success"])
        self.assertEqual(corpo["error_type"], "ValidationError")
        self.assertEqual(corpo["details"]["erros"][0]["campo"], "umidade_solo")

    def test_modelo_indisponivel_retorna_503(self):
        with patch.object(api.servico_predicao, "prever", side_effect=ModeloIndisponivelError("sem pkl")):
            resposta = self.client.post("/risco", json=BAIXO_RISCO, headers=_cabecalho("operador"))

        self.assertEqual(resposta.status_code, 503)
        self.assertEqual(resposta.json()["error_type"], "ModeloIndisponivel")

    def test_erro_inesperado_retorna_500_sem_vazar_detalhes(self):
        with patch.object(api.servico_predicao, "prever", side_effect=RuntimeError("segredo interno")):
            resposta = self.client.post("/risco", json=BAIXO_RISCO, headers=_cabecalho("operador"))

        self.assertEqual(resposta.status_code, 500)
        self.assertNotIn("segredo interno", resposta.text)
        self.assertEqual(resposta.json()["error_type"], "ErroInterno")

    def test_http_exception_mantem_formato_detail(self):
        resposta = self.client.post("/risco", json=BAIXO_RISCO)

        self.assertEqual(resposta.status_code, 401)
        self.assertIn("detail", resposta.json())


class TestRelatorios(_TestComApi):

    def _registrar_operacoes(self):
        for payload in (
            {**BAIXO_RISCO, "regiao": "Sorriso/MT"},
            {**ALTO_RISCO, "regiao": "Sorriso/MT"},
            {**ALTO_RISCO, "equipamento": "Trator"},
        ):
            self.assertEqual(self.client.post("/risco", json=payload, headers=_cabecalho("operador")).status_code, 200)

    def test_relatorios_offline_agregam_o_historico_local(self):
        self._registrar_operacoes()
        cabecalho = _cabecalho("gestor")

        por_equipamento = self.client.get("/api/v1/relatorios/risco-por-equipamento", headers=cabecalho).json()
        por_regiao = self.client.get("/api/v1/relatorios/risco-por-regiao", headers=cabecalho).json()
        tendencia = self.client.get("/api/v1/relatorios/tendencia-diaria", headers=cabecalho).json()

        self.assertEqual(por_equipamento["fonte"], "historico_local")
        trator = next(l for l in por_equipamento["dados"] if l["equipamento"] == "Trator")
        self.assertEqual(trator["total_operacoes"], 2)
        self.assertEqual(trator["pct_alto"] + trator["pct_medio"] + trator["pct_baixo"], 100)
        regioes = {l["regiao"]: l["total_operacoes"] for l in por_regiao["dados"]}
        self.assertEqual(regioes, {"Sorriso/MT": 2, "Não informada": 1})
        self.assertEqual(tendencia["dados"][0]["total_operacoes"], 3)

    def test_relatorio_usa_views_do_oracle_quando_disponivel(self):
        linhas = [{"data": datetime(2000, 1, 1), "total_operacoes": 1, "score_medio": 10, "alertas_alto": 0},
                  {"data": datetime.now(), "total_operacoes": 4, "score_medio": 55, "alertas_alto": 2}]
        with patch.object(api.servico_persistencia, "consultar_view", return_value=linhas) as consultar:
            resposta = self.client.get("/api/v1/relatorios/tendencia-diaria?dias=7", headers=_cabecalho("analista"))

        consultar.assert_called_once_with("VW_TENDENCIA_DIARIA")
        corpo = resposta.json()
        self.assertEqual(corpo["fonte"], "oracle")
        self.assertEqual(corpo["total_registros"], 1)

    def test_relatorios_exigem_permissao_de_dashboard(self):
        self.assertEqual(self.client.get("/api/v1/relatorios/risco-por-regiao").status_code, 401)
        self.assertEqual(
            self.client.get("/api/v1/relatorios/risco-por-regiao", headers=_cabecalho("operador")).status_code, 403
        )


class TestAlertasAPI(_TestComApi):

    def setUp(self):
        super().setUp()
        self.alerta = {
            "id_alerta": 912,
            "id_operacao": 102,
            "equipamento": "Trator",
            "nivel_risco": "ALTO",
            "score_risco": 81.5,
            "data_alerta": datetime(2026, 9, 27, 10, 30),
            "regiao": "Sorriso/MT",
            "reconhecido_por": None,
            "reconhecido_em": None,
        }

    def test_lista_alertas_retorna_id_alerta_real_e_estado(self):
        with patch.object(api, "_verificar_oracle_alertas"), patch.object(
            api.servico_persistencia, "listar_alertas", return_value=[self.alerta]
        ) as listar:
            resposta = self.client.get(
                "/api/v1/alertas?nivel_risco=ALTO&limite=20",
                headers=_cabecalho("gestor"),
            )

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["dados"][0]["id_alerta"], 912)
        self.assertNotEqual(resposta.json()["dados"][0]["id_alerta"], self.alerta["id_operacao"])
        self.assertFalse(resposta.json()["dados"][0]["reconhecido"])
        listar.assert_called_once_with("ALTO", 20)

    def test_lista_alertas_sem_jwt_retorna_401(self):
        resposta = self.client.get("/api/v1/alertas")
        self.assertEqual(resposta.status_code, 401)

    def test_reconhecimento_sem_jwt_retorna_401(self):
        resposta = self.client.patch("/api/v1/alertas/912/reconhecimento")
        self.assertEqual(resposta.status_code, 401)

    def test_reconhecimento_rejeita_todos_os_perfis_exceto_gestor(self):
        for perfil in ("operador", "visitante", "analista", "admin"):
            with self.subTest(perfil=perfil):
                resposta = self.client.patch(
                    "/api/v1/alertas/912/reconhecimento",
                    headers=_cabecalho(perfil),
                )
                self.assertEqual(resposta.status_code, 403)

    def test_lista_alertas_sem_oracle_retorna_503(self):
        resposta = self.client.get("/api/v1/alertas", headers=_cabecalho("gestor"))
        self.assertEqual(resposta.status_code, 503)

    def test_gestor_reconhece_alerta_com_usuario_do_jwt_e_horario_persistido(self):
        reconhecido_em = datetime(2026, 9, 27, 10, 45)
        alerta_persistido = {
            **self.alerta,
            "reconhecido_por": "usr_gestor",
            "reconhecido_em": reconhecido_em,
        }
        with patch.object(api, "_verificar_oracle_alertas"), patch.object(
            api.servico_persistencia, "reconhecer_alerta", return_value=alerta_persistido
        ) as reconhecer:
            resposta = self.client.patch(
                "/api/v1/alertas/912/reconhecimento",
                json={
                    "reconhecido_por": "usuario-forjado",
                    "reconhecido_em": "2000-01-01T00:00:00",
                },
                headers=_cabecalho("gestor"),
            )

        self.assertEqual(resposta.status_code, 200)
        corpo = resposta.json()
        self.assertEqual(corpo["id_alerta"], 912)
        self.assertTrue(corpo["reconhecido"])
        self.assertEqual(corpo["reconhecido_por"], "usr_gestor")
        self.assertEqual(corpo["reconhecido_em"], reconhecido_em.isoformat())
        reconhecer.assert_called_once_with(912, "usr_gestor")

    def test_alerta_inexistente_retorna_404(self):
        with patch.object(api, "_verificar_oracle_alertas"), patch.object(
            api.servico_persistencia, "reconhecer_alerta", return_value=None
        ) as reconhecer:
            resposta = self.client.patch(
                "/api/v1/alertas/999999/reconhecimento",
                headers=_cabecalho("gestor"),
            )

        self.assertEqual(resposta.status_code, 404)
        reconhecer.assert_called_once_with(999999, "usr_gestor")

    def test_reconhecimento_repetido_preserva_primeiro_usuario_e_horario(self):
        alerta_persistido = {
            **self.alerta,
            "reconhecido_por": "usr_gestor",
            "reconhecido_em": datetime(2026, 9, 27, 10, 45),
        }
        with patch.object(api, "_verificar_oracle_alertas"), patch.object(
            api.servico_persistencia, "reconhecer_alerta", return_value=alerta_persistido
        ) as reconhecer:
            primeira = self.client.patch(
                "/api/v1/alertas/912/reconhecimento", headers=_cabecalho("gestor")
            )
            segunda = self.client.patch(
                "/api/v1/alertas/912/reconhecimento", headers=_cabecalho("gestor")
            )

        self.assertEqual(primeira.status_code, 200)
        self.assertEqual(segunda.status_code, 200)
        self.assertEqual(primeira.json()["reconhecido_por"], segunda.json()["reconhecido_por"])
        self.assertEqual(primeira.json()["reconhecido_em"], segunda.json()["reconhecido_em"])
        self.assertEqual(reconhecer.call_count, 2)

    def test_body_nao_escolhe_o_alerta_a_atualizar(self):
        with patch.object(api, "_verificar_oracle_alertas"), patch.object(
            api.servico_persistencia, "reconhecer_alerta", return_value=self.alerta
        ) as reconhecer:
            resposta = self.client.patch(
                "/api/v1/alertas/912/reconhecimento",
                json={"id_alerta": 777, "usuario_id": "forjado"},
                headers=_cabecalho("gestor"),
            )

        self.assertEqual(resposta.status_code, 200)
        reconhecer.assert_called_once_with(912, "usr_gestor")


class TestServicoRelatorios(unittest.TestCase):

    def test_historico_vazio_gera_relatorios_vazios(self):
        with tempfile.TemporaryDirectory() as pasta:
            persistencia = MagicMock()
            persistencia.consultar_view.side_effect = BancoNaoConfiguradoError()
            servico = ServicoRelatorios(persistencia, HistoricoLocal(Path(pasta) / "vazio.csv"))

            self.assertEqual(servico.risco_por_equipamento(), ("historico_local", []))
            self.assertEqual(servico.risco_por_regiao(), ("historico_local", []))
            self.assertEqual(servico.tendencia_diaria(30), ("historico_local", []))


if __name__ == "__main__":
    unittest.main()
