# -*- coding: utf-8 -*-
"""
Executa o fluxo ponta a ponta do AgroRisk AI sem intervenção humana.

  coleta (integração) → POST /risco (validação → modelo → persistência)
  → relatórios (equipamento, região, tendência) → trilha de auditoria

Funciona com Oracle configurado (.env) ou offline, usando o histórico
local. Sai com código 0 se todas as verificações passarem e 1 caso
contrário.

Uso:
    python scripts/executar_fluxo_completo.py
    python scripts/executar_fluxo_completo.py --operacoes 20 --clima-real
    python scripts/executar_fluxo_completo.py --historico-temporario
"""

import argparse
import logging
import sys
import tempfile
import time
from datetime import datetime
from itertools import cycle
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from fastapi.testclient import TestClient

import backend.main as api
from backend.config import settings
from integracao.coletor import ColetorFontes
from integracao.contrato import CIDADES_GLEBA
from security.audit.logger import TipoEvento
from security.auth.jwt_handler import JWTHandler

CENARIOS = ["critico", "moderado", "seguro"]
EQUIPAMENTOS = ["Trator", "Colheitadeira", "Pulverizador"]

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s", force=True)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("AgroRisk").setLevel(logging.ERROR)
# Só tira a auditoria do console; baixar o nível dela desligaria a gravação em auditoria.log.
logging.getLogger("auditoria").propagate = False
log = logging.getLogger("fluxo")


class FalhaNoFluxo(Exception):
    pass


def verificar(condicao: bool, mensagem: str) -> None:
    if not condicao:
        raise FalhaNoFluxo(mensagem)
    log.info(f"  OK  {mensagem}")


def cabecalho(usuario: str, perfil: str) -> dict:
    token = JWTHandler(secret_key=settings.jwt_secret_key).criar_access_token({"sub": usuario, "role": perfil})
    return {"Authorization": f"Bearer {token}"}


def total_no_relatorio(client: TestClient, headers: dict) -> tuple[str, int]:
    resposta = client.get("/api/v1/relatorios/risco-por-equipamento", headers=headers)
    verificar(resposta.status_code == 200, f"relatório por equipamento respondeu {resposta.status_code}")
    corpo = resposta.json()
    return corpo["fonte"], sum(linha["total_operacoes"] for linha in corpo["dados"])


def executar(operacoes: int, clima_real: bool) -> None:
    client = TestClient(api.app)
    execucao = f"fluxo-{datetime.now():%Y%m%d%H%M%S%f}"
    gestor = cabecalho(execucao, "gestor")
    admin = cabecalho(f"{execucao}-auditor", "admin")

    log.info("[1/5] Inicialização")
    verificar(api.servico_predicao.disponivel, "modelo Random Forest carregado")
    if api.servico_persistencia.configurado:
        log.info("  Oracle configurado: operações serão gravadas no banco")
    else:
        log.info("  Oracle não configurado: modo offline, operações vão para o histórico local")
    log.info(f"  Histórico local: {api.historico_local.caminho}")

    log.info("[2/5] Estado inicial dos relatórios")
    fonte, total_antes = total_no_relatorio(client, gestor)
    log.info(f"  fonte={fonte} operações já registradas={total_antes}")

    log.info(f"[3/5] Coleta e previsão de {operacoes} operações (clima real: {clima_real})")
    coletor = ColetorFontes()
    cenarios, cidades, equipamentos = cycle(CENARIOS), cycle(CIDADES_GLEBA), cycle(EQUIPAMENTOS)
    ids = set()
    for numero in range(1, operacoes + 1):
        cidade, cenario = next(cidades), next(cenarios)
        coleta = coletor.coletar(
            cenario=cenario,
            usar_clima_real=clima_real,
            equipamento=next(equipamentos),
            cidade=cidade["cidade"],
            estado=cidade["estado"],
        )
        payload = {**coleta.para_backend(), "regiao": cidade["label"]}

        inicio = time.perf_counter()
        resposta = client.post("/risco", json=payload, headers=gestor)
        duracao_ms = (time.perf_counter() - inicio) * 1000

        if resposta.status_code != 200:
            raise FalhaNoFluxo(f"POST /risco respondeu {resposta.status_code}: {resposta.text}")
        corpo = resposta.json()
        previsao = corpo["previsao"]
        ids.add(corpo["operacao_id"])
        log.info(
            f"  #{numero:02d} {payload['equipamento']:<13} {cidade['label']:<18} cenário={cenario:<8} "
            f"→ {previsao['nivel_risco']:<5} score={previsao['score']:6.2f} id={corpo['operacao_id']} "
            f"({duracao_ms:.0f} ms, fonte={coleta.metadata['fonte_dados']})"
        )
    verificar(len(ids) == operacoes, f"{operacoes} operações com IDs únicos")

    log.info("[4/5] Recuperação pelos relatórios")
    fonte, total_depois = total_no_relatorio(client, gestor)
    verificar(total_depois - total_antes == operacoes, f"relatório ({fonte}) contabilizou as {operacoes} novas operações")
    for rota in ("risco-por-regiao", "tendencia-diaria"):
        resposta = client.get(f"/api/v1/relatorios/{rota}", headers=gestor)
        verificar(resposta.status_code == 200 and resposta.json()["dados"], f"relatório {rota} com dados")
    for linha in client.get("/api/v1/relatorios/risco-por-regiao", headers=gestor).json()["dados"]:
        log.info(
            f"  {linha['regiao']:<18} operações={linha['total_operacoes']:<4} "
            f"alto={linha['pct_alto']:5.1f}% score médio={linha['score_medio']:.2f}"
        )

    log.info("[5/5] Trilha de auditoria")
    resposta = client.get(
        "/api/v1/auditoria/logs",
        params={"usuario_id": execucao, "tipo_evento": TipoEvento.PREVISAO_EXECUTADA.value, "page_size": 500},
        headers=admin,
    )
    verificar(resposta.status_code == 200, "consulta de auditoria autorizada para admin")
    eventos = resposta.json()["logs"]
    verificar(len(eventos) == operacoes, f"{operacoes} previsões registradas na auditoria")
    completos = all({"entrada", "score", "nivel_risco", "recomendacao"} <= set(e["detalhes"]) for e in eventos)
    verificar(completos, "cada evento traz entrada, score, nível de risco e recomendação")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--operacoes", type=int, default=12, help="quantidade de operações simuladas (padrão: 12)")
    parser.add_argument("--clima-real", action="store_true", help="busca chuva e temperatura na Open-Meteo")
    parser.add_argument(
        "--historico-temporario",
        action="store_true",
        help="usa um histórico local descartável em vez de data/historico/",
    )
    args = parser.parse_args()

    if args.historico_temporario:
        api.historico_local.caminho = Path(tempfile.mkdtemp()) / "operacoes_offline.csv"

    inicio = time.perf_counter()
    try:
        executar(args.operacoes, args.clima_real)
    except FalhaNoFluxo as falha:
        log.error(f"FALHA: {falha}")
        return 1
    log.info(f"Fluxo ponta a ponta concluído com sucesso em {time.perf_counter() - inicio:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
