from fastapi import FastAPI, Depends, HTTPException

from backend.models.request import OperacaoAgricolaRequest
from backend.models.response import OperacaoResponse
from backend.services.predicao import ServicoPredicao
from backend.services.persistencia import ServicoPersistencia
from backend.utils.logger import logger

from security.auth.dependencies import requer_permissao
from security.rbac.roles import Permissao
from security.audit import auditoria

app = FastAPI(
    title="AgroRisk AI",
    description="API para previsão de risco em operações agrícolas.",
    version="1.0.0",
)


servico_predicao = ServicoPredicao()
servico_persistencia = ServicoPersistencia()


@app.get("/")
def raiz():
    return {
        "mensagem": "AgroRisk AI API",
        "status": "online",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "servico": "AgroRisk AI",
    }


@app.post("/risco", response_model=OperacaoResponse)
def prever_risco(
        entrada: OperacaoAgricolaRequest,
        usuario: dict = Depends(requer_permissao(Permissao.EXECUTAR_PREVISAO)),
    ):
    try:
        # 1. Executa a previsão de risco
        previsao = servico_predicao.prever(entrada)

        # 2. Persiste a operação e o alerta no Oracle
        operacao_id = servico_persistencia.salvar_operacao(
            entrada,
            previsao,
        )

        logger.info(f"Operação {operacao_id} salva com sucesso")

        auditoria.registrar(
            evento="PREVISAO_EXECUTADA",
            usuario_id=usuario.get("user_id"),
            detalhes={
                "operacao_id": operacao_id,
                "nivel_risco": previsao.nivel_risco,
            },
        )

        # 3. Retorna a resposta completa
        return OperacaoResponse(
            success=True,
            operacao_id=operacao_id,
            previsao=previsao,
            metadata={
                "fonte_dados": entrada.fonte_dados,
                "equipamento": entrada.equipamento,
            },
        )

    except Exception as erro:
        logger.error(f"Erro na previsão de risco: {erro}")

        raise HTTPException(
            status_code=500,
            detail=f"Erro ao realizar previsão de risco: {str(erro)}",
        )
