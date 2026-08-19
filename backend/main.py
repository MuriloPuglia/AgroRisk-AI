from fastapi import FastAPI, HTTPException

from backend.models.request import OperacaoAgricolaRequest
from backend.models.response import PrevisaoRisco
from backend.services.predicao import ServicoPredicao


app = FastAPI(
    title="AgroRisk AI",
    description="API para previsão de risco em operações agrícolas.",
    version="1.0.0",
)


servico_predicao = ServicoPredicao()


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


@app.post("/risco", response_model=PrevisaoRisco)
def prever_risco(entrada: OperacaoAgricolaRequest):
    try:
        return servico_predicao.prever(entrada)

    except Exception as erro:
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao realizar previsão de risco: {str(erro)}",
        )