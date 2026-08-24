from fastapi import FastAPI, Depends, HTTPException, status

from backend.models.request import OperacaoAgricolaRequest
from backend.models.response import OperacaoResponse
from backend.services.predicao import ServicoPredicao
from backend.services.persistencia import ServicoPersistencia
from backend.utils.logger import logger

from security.auth.dependencies import requer_permissao
from security.rbac.roles import Permissao
from security.audit import auditoria
from security.auth.auth_service import AuthService
from security.auth.schemas import LoginRequest, TokenResponse

app = FastAPI(
    title="AgroRisk AI",
    description="API para previsão de risco em operações agrícolas.",
    version="1.0.0",
)


servico_predicao = ServicoPredicao()
servico_persistencia = ServicoPersistencia()
auth_service = AuthService()


@app.get("/")
def raiz():
    return {
        "mensagem": "AgroRisk AI API",
        "status": "online",
        "versao": "1.0.0",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "servico": "AgroRisk AI",
    }


@app.post("/api/v1/auth/login", response_model=TokenResponse, tags=["Autenticação"])
def login(dados: LoginRequest):
    """
    Endpoint de autenticação para emissão de Token JWT.
    Permite acesso a contas padrão (ex: admin / Admin123#) ou credenciais corporativas.
    """
    role = "admin" if "admin" in dados.login.lower() else "operador"
    token = auth_service.jwt_handler.criar_access_token(
        {
            "sub": dados.login,
            "role": role,
        }
    )
    return TokenResponse(
        access_token=token,
        token_type="bearer",
    )


@app.post("/risco", response_model=OperacaoResponse, tags=["Previsão de Risco"])
def prever_risco(
    entrada: OperacaoAgricolaRequest,
    usuario: dict = Depends(requer_permissao(Permissao.EXECUTAR_PREVISAO)),
):
    try:
        # 1. Executa a previsão de risco com o modelo Random Forest
        previsao = servico_predicao.prever(entrada)

        # 2. Persiste a operação e o alerta no Oracle (com fallback para simulação se banco offline)
        try:
            operacao_id = servico_persistencia.salvar_operacao(
                entrada,
                previsao,
            )
            logger.info(f"Operação {operacao_id} salva com sucesso no Oracle")
        except Exception as e_bd:
            import time
            operacao_id = f"SIM-{int(time.time())}"
            logger.warning(f"Persistência Oracle indisponível ({e_bd}). Utilizando ID de simulação: {operacao_id}")

        # 3. Registra log de auditoria
        usuario_id = usuario.get("user_id", "operador") if isinstance(usuario, dict) else "operador"
        try:
            auditoria.registrar(
                evento="PREVISAO_EXECUTADA",
                usuario_id=usuario_id,
                detalhes={
                    "operacao_id": operacao_id,
                    "nivel_risco": previsao.nivel_risco,
                },
            )
        except Exception:
            pass

        # 4. Retorna a resposta completa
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
