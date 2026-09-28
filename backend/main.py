from fastapi import FastAPI, Depends, HTTPException, Query, status, Request
from typing import Optional

from backend.config import settings
from backend.excecoes import registrar_handlers
from backend.models.request import OperacaoAgricolaRequest
from backend.models.response import AlertaResponse, AlertasResponse, OperacaoResponse, RelatorioResponse
from backend.services.historico_local import HistoricoLocal
from backend.services.persistencia import BancoEmPausaError, BancoNaoConfiguradoError, ServicoPersistencia
from backend.services.predicao import ServicoPredicao
from backend.services.relatorios import ServicoRelatorios
from backend.usecases.prever_risco import PreverRisco

from security.auth.dependencies import obter_usuario_atual, requer_permissao
from security.rbac.roles import Permissao
from security.audit.logger import TipoEvento, audit_logger
from security.auth.auth_service import AuthService
from security.auth.schemas import LoginRequest, TokenResponse

app = FastAPI(
    title="AgroRisk AI",
    description="API para previsão de risco em operações agrícolas.",
    version="1.0.0",
)
registrar_handlers(app)


servico_predicao = ServicoPredicao()
servico_persistencia = ServicoPersistencia()
historico_local = HistoricoLocal(settings.historico_local_path)
prever_risco_usecase = PreverRisco(servico_predicao, servico_persistencia, historico_local, audit_logger)
servico_relatorios = ServicoRelatorios(servico_persistencia, historico_local)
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
async def login(dados: LoginRequest, request: Request):
    """
    Endpoint de autenticação para emissão de Token JWT.
    
    Valida credenciais contra base YAML/JSON persistida com bcrypt,
    verifica se usuário está ativo, registra eventos em auditoria
    e retorna access_token JWT.
    
    Proteção contra brute force:
    - Máximo de 5 tentativas por IP em 10 minutos
    - Bloqueio temporário após exceder limite
    
    Credenciais padrão:
    - admin / Admin123# (perfil: admin)
    - gestor / Gestor123# (perfil: gestor)
    - operador / Operador123# (perfil: operador)
    - analista / Analista123# (perfil: analista)
    - visitante / Visitante123# (perfil: visitante)
    """
    from security.auth.user_repository import user_repository
    from security.auth.rate_limiter import rate_limiter
    from security.audit.logger import TipoEvento
    
    ip_origem = request.client.host
    
    # Verificar se IP está bloqueado por rate limiting
    if rate_limiter.esta_bloqueado(ip_origem):
        tempo_restante = rate_limiter.tempo_bloqueio_restante(ip_origem)
        
        audit_logger.registrar_evento(
            tipo_evento=TipoEvento.RATE_LIMIT_EXCEDIDO,
            usuario_id=None,
            ip_origem=ip_origem,
            recurso_acessado="/api/v1/auth/login",
            sucesso=False,
            detalhes={
                "motivo": "IP bloqueado por muitas tentativas",
                "minutos_restantes": tempo_restante,
            }
        )
        
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Muitas tentativas de login. Tente novamente em {tempo_restante} minutos.",
        )
    
    # Buscar usuário no repositório
    usuario = user_repository.buscar_por_login(dados.login)
    
    try:
        # Validar credenciais via AuthService
        token_response = auth_service.autenticar(dados, usuario)
        
        # Registrar login bem-sucedido e emissão de token em auditoria
        audit_logger.registrar_evento(
            tipo_evento=TipoEvento.LOGIN,
            usuario_id=usuario["id"],
            ip_origem=ip_origem,
            recurso_acessado="/api/v1/auth/login",
            sucesso=True,
        )
        audit_logger.registrar_evento(
            tipo_evento=TipoEvento.TOKEN_EMITIDO,
            usuario_id=usuario["id"],
            ip_origem=ip_origem,
            recurso_acessado="/api/v1/auth/login",
            sucesso=True,
            detalhes={"token_type": "bearer"},
        )
        
        # Resetar contadores de tentativas falhas (usuário e IP)
        user_repository.resetar_tentativas_login(dados.login)
        rate_limiter.resetar_tentativas(ip_origem)
        
        return token_response
        
    except HTTPException as e:
        # Registrar falha de autenticação em auditoria
        usuario_id = usuario.get("id") if usuario else None
        
        audit_logger.registrar_evento(
            tipo_evento=TipoEvento.FALHA_AUTENTICACAO,
            usuario_id=usuario_id,
            ip_origem=ip_origem,
            recurso_acessado="/api/v1/auth/login",
            sucesso=False,
            detalhes={"motivo": e.detail}
        )
        
        # Incrementar contadores de tentativas falhas
        if usuario:
            user_repository.incrementar_tentativas_login(dados.login)
        
        rate_limiter.registrar_tentativa(ip_origem)
        
        raise


@app.post("/api/v1/auth/logout", tags=["Autenticação"])
async def logout(
    request: Request,
    usuario: dict = Depends(obter_usuario_atual),
):
    """
    Endpoint de logout para revogar token JWT.
    
    Adiciona o token atual à blacklist e registra
    evento de logout em auditoria.
    """
    from security.auth.token_blacklist import token_blacklist
    from security.auth.dependencies import security
    
    # Extrair token do header
    credenciais = await security(request)
    token = credenciais.credentials
    
    # Adicionar à blacklist
    token_blacklist.revogar_token(token)
    
    # Registrar logout em auditoria
    ip_origem = request.client.host
    audit_logger.registrar_evento(
        tipo_evento=TipoEvento.LOGOUT,
        usuario_id=usuario.get("user_id"),
        ip_origem=ip_origem,
        recurso_acessado="/api/v1/auth/logout",
        sucesso=True,
    )
    
    return {"mensagem": "Logout realizado com sucesso."}


@app.get("/api/v1/auditoria/logs", tags=["Auditoria"])
async def consultar_logs(
    request: Request,
    page: int = 1,
    page_size: int = 50,
    tipo_evento: Optional[str] = None,
    usuario_id: Optional[str] = None,
    data_inicio: Optional[str] = None,
    data_fim: Optional[str] = None,
    sucesso: Optional[bool] = None,
    usuario: dict = Depends(requer_permissao(Permissao.CONSULTAR_LOGS)),
):
    """
    Endpoint para consultar logs de auditoria.
    
    Apenas Admin e Analista têm permissão (CONSULTAR_LOGS).
    
    Args:
        page: Número da página (começa em 1).
        page_size: Tamanho da página (default: 50).
        tipo_evento: Filtrar por tipo de evento (ex: LOGIN, PREVISAO_EXECUTADA).
        usuario_id: Filtrar por ID do usuário.
        data_inicio: Filtrar a partir desta data (ISO 8601).
        data_fim: Filtrar até esta data (ISO 8601).
        sucesso: Filtrar por sucesso ou falha.
        
    Returns:
        Lista paginada de logs com metadados.
    """
    from security.audit.log_query import log_query_service
    from datetime import datetime
    
    ip_origem = request.client.host
    
    # Registrar acesso à auditoria
    audit_logger.registrar_evento(
        tipo_evento=TipoEvento.ACESSO_API,
        usuario_id=usuario.get("user_id"),
        ip_origem=ip_origem,
        recurso_acessado="/api/v1/auditoria/logs",
        sucesso=True,
        detalhes={
            "filtros": {
                "page": page,
                "tipo_evento": tipo_evento,
                "usuario_id": usuario_id,
            }
        }
    )
    
    # Parsear datas se fornecidas
    data_inicio_dt = None
    data_fim_dt = None
    
    if data_inicio:
        try:
            data_inicio_dt = datetime.fromisoformat(data_inicio)
        except ValueError:
            pass
    
    if data_fim:
        try:
            data_fim_dt = datetime.fromisoformat(data_fim)
        except ValueError:
            pass
    
    # Consultar logs
    resultado = log_query_service.consultar(
        page=page,
        page_size=page_size,
        tipo_evento=tipo_evento,
        usuario_id=usuario_id,
        data_inicio=data_inicio_dt,
        data_fim=data_fim_dt,
        sucesso=sucesso,
    )
    
    return resultado


@app.get("/api/v1/auditoria/estatisticas", tags=["Auditoria"])
async def estatisticas_auditoria(
    request: Request,
    usuario: dict = Depends(requer_permissao(Permissao.CONSULTAR_LOGS)),
):
    """
    Endpoint para obter estatísticas de auditoria.
    
    Apenas Admin e Analista têm permissão (CONSULTAR_LOGS).
    
    Returns:
        Estatísticas gerais dos eventos de auditoria.
    """
    from security.audit.log_query import log_query_service
    
    ip_origem = request.client.host
    
    # Registrar acesso
    audit_logger.registrar_evento(
        tipo_evento=TipoEvento.ACESSO_API,
        usuario_id=usuario.get("user_id"),
        ip_origem=ip_origem,
        recurso_acessado="/api/v1/auditoria/estatisticas",
        sucesso=True,
    )
    
    return log_query_service.estatisticas()


@app.post("/risco", response_model=OperacaoResponse, tags=["Previsão de Risco"])
def prever_risco(
    entrada: OperacaoAgricolaRequest,
    request: Request,
    usuario: dict = Depends(requer_permissao(Permissao.EXECUTAR_PREVISAO)),
):
    resultado = prever_risco_usecase.executar(
        entrada,
        usuario_id=usuario.get("user_id"),
        ip_origem=request.client.host if request.client else None,
        recurso=request.url.path,
    )

    return OperacaoResponse(
        success=True,
        operacao_id=resultado.operacao_id,
        previsao=resultado.previsao,
        metadata={
            "fonte_dados": entrada.fonte_dados,
            "equipamento": entrada.equipamento,
            "persistido_no_oracle": resultado.persistido_no_oracle,
        },
    )


def _relatorio(request: Request, usuario: dict, fonte: str, dados: list[dict]) -> RelatorioResponse:
    audit_logger.registrar_evento(
        tipo_evento=TipoEvento.ACESSO_API,
        usuario_id=usuario.get("user_id"),
        ip_origem=request.client.host if request.client else None,
        recurso_acessado=request.url.path,
        sucesso=True,
        detalhes={"fonte": fonte, "registros": len(dados)},
    )
    return RelatorioResponse(fonte=fonte, total_registros=len(dados), dados=dados)


@app.get("/api/v1/relatorios/risco-por-equipamento", response_model=RelatorioResponse, tags=["Relatórios"])
def relatorio_risco_por_equipamento(
    request: Request,
    usuario: dict = Depends(requer_permissao(Permissao.ACESSAR_DASHBOARD)),
):
    """Distribuição de risco (% ALTO/MEDIO/BAIXO) e score médio por equipamento."""
    fonte, dados = servico_relatorios.risco_por_equipamento()
    return _relatorio(request, usuario, fonte, dados)


@app.get("/api/v1/relatorios/risco-por-regiao", response_model=RelatorioResponse, tags=["Relatórios"])
def relatorio_risco_por_regiao(
    request: Request,
    usuario: dict = Depends(requer_permissao(Permissao.ACESSAR_DASHBOARD)),
):
    """Distribuição de risco e score médio por região (Cidade/UF)."""
    fonte, dados = servico_relatorios.risco_por_regiao()
    return _relatorio(request, usuario, fonte, dados)


@app.get("/api/v1/relatorios/tendencia-diaria", response_model=RelatorioResponse, tags=["Relatórios"])
def relatorio_tendencia_diaria(
    request: Request,
    dias: int = Query(30, ge=1, le=365, description="Janela em dias, contando hoje"),
    usuario: dict = Depends(requer_permissao(Permissao.ACESSAR_DASHBOARD)),
):
    """Série diária de operações, score médio e alertas de risco ALTO."""
    fonte, dados = servico_relatorios.tendencia_diaria(dias)
    return _relatorio(request, usuario, fonte, dados)


def _serializar_alerta(alerta: dict) -> dict:
    reconhecido_em = alerta.get("reconhecido_em")
    return {
        "id_alerta": alerta["id_alerta"],
        "id_operacao": alerta.get("id_operacao"),
        "equipamento": alerta.get("equipamento"),
        "nivel": alerta["nivel_risco"],
        "score": alerta.get("score_risco"),
        "data": alerta.get("data_alerta"),
        "local": alerta.get("regiao"),
        "reconhecido": reconhecido_em is not None,
        "reconhecido_por": alerta.get("reconhecido_por"),
        "reconhecido_em": reconhecido_em,
    }


def _verificar_oracle_alertas() -> None:
    if not servico_persistencia.configurado:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Reconhecimento de alertas requer Oracle disponível.",
        )


@app.get("/api/v1/alertas", response_model=AlertasResponse, tags=["Alertas"])
def listar_alertas(
    nivel_risco: Optional[str] = Query(None, pattern="^(ALTO|MEDIO|BAIXO)$"),
    limite: int = Query(20, ge=1, le=100),
    usuario: dict = Depends(requer_permissao(Permissao.ACESSAR_DASHBOARD)),
):
    _verificar_oracle_alertas()
    try:
        dados = servico_persistencia.listar_alertas(nivel_risco, limite)
    except (BancoNaoConfiguradoError, BancoEmPausaError):
        raise HTTPException(status_code=503, detail="Banco de dados indisponível.")
    alertas = [_serializar_alerta(alerta) for alerta in dados]
    return {"total": len(alertas), "dados": alertas}


@app.patch(
    "/api/v1/alertas/{id_alerta}/reconhecimento",
    response_model=AlertaResponse,
    tags=["Alertas"],
)
def reconhecer_alerta(
    id_alerta: int,
    request: Request,
    usuario: dict = Depends(requer_permissao(Permissao.RECONHECER_ALERTA)),
):
    _verificar_oracle_alertas()
    usuario_id = usuario.get("user_id")
    if not usuario_id:
        raise HTTPException(status_code=401, detail="Token sem identificação de usuário.")
    try:
        alerta = servico_persistencia.reconhecer_alerta(id_alerta, str(usuario_id))
    except (BancoNaoConfiguradoError, BancoEmPausaError):
        raise HTTPException(status_code=503, detail="Banco de dados indisponível.")
    if alerta is None:
        raise HTTPException(status_code=404, detail="Alerta não encontrado.")
    audit_logger.registrar_evento(
        tipo_evento=TipoEvento.ALERTA_RECONHECIDO,
        usuario_id=str(usuario_id),
        ip_origem=request.client.host if request.client else None,
        recurso_acessado=request.url.path,
        sucesso=True,
        detalhes={"id_alerta": id_alerta},
    )
    return _serializar_alerta(alerta)
