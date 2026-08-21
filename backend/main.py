from fastapi import FastAPI, HTTPException

from backend.models.request import OperacaoAgricolaRequest
from backend.models.response import OperacaoResponse
from backend.services.predicao import ServicoPredicao
from backend.services.persistencia import ServicoPersistencia
from backend.utils.logger import configurar_logger


logger = configurar_logger()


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
def prever_risco(entrada: OperacaoAgricolaRequest):
    try:
        # 1. Executa a previsão de risco
        previsao = servico_predicao.prever(entrada)

        # 2. Persiste a operação e o alerta no Oracle
        operacao_id = servico_persistencia.salvar_operacao(
            entrada,
            previsao,
        )

        logger.info(f"Operação {operacao_id} salva com sucesso")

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