"""
Schemas Pydantic para respostas da API.
Define os modelos de saída padronizados.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class PrevisaoRisco(BaseModel):
    """Resultado da previsão de risco."""

    score: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Score de risco de 0 a 100"
    )

    nivel_risco: Literal["BAIXO", "MEDIO", "ALTO"] = Field(
        ...,
        description="Classificação do nível de risco"
    )

    probabilidade_baixo: float = Field(
        ...,
        description="Probabilidade de risco baixo (%)"
    )

    probabilidade_medio: float = Field(
        ...,
        description="Probabilidade de risco médio (%)"
    )

    probabilidade_alto: float = Field(
        ...,
        description="Probabilidade de risco alto (%)"
    )

    recomendacao: str = Field(
        ...,
        description="Recomendação operacional"
    )

    fatores_principais: list[str] = Field(
        default_factory=list,
        description="Principais fatores que influenciaram o score"
    )


class OperacaoResponse(BaseModel):
    """Resposta completa da API para uma operação."""

    success: bool = Field(
        ...,
        description="Indica se a operação foi bem-sucedida"
    )

    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="Timestamp da resposta"
    )

    operacao_id: str = Field(
        ...,
        description="ID único da operação persistida no banco"
    )

    previsao: PrevisaoRisco

    metadata: dict = Field(
        default_factory=dict,
        description="Metadados adicionais"
    )


class RelatorioResponse(BaseModel):
    """Relatório agregado de risco consumido pelo dashboard."""

    fonte: Literal["oracle", "historico_local"] = Field(
        ...,
        description="Origem dos dados: views do Oracle ou histórico local (modo offline)"
    )

    gerado_em: datetime = Field(default_factory=datetime.now)

    total_registros: int

    dados: list[dict] = Field(
        ...,
        description="Linhas do relatório, com os mesmos campos das views analíticas"
    )


class AlertaResponse(BaseModel):
    """Alerta persistido, incluindo seu estado de reconhecimento."""

    id_alerta: int
    id_operacao: int | None = None
    equipamento: str | None = None
    nivel: str
    score: float | None = None
    data: datetime | None = None
    local: str | None = None
    reconhecido: bool
    reconhecido_por: str | None = None
    reconhecido_em: datetime | None = None


class AlertasResponse(BaseModel):
    """Lista de alertas persistidos."""

    total: int
    dados: list[AlertaResponse]


class ErrorResponse(BaseModel):
    """Resposta de erro padronizada."""

    success: bool = Field(default=False)

    timestamp: datetime = Field(
        default_factory=datetime.now
    )

    error_type: str = Field(
        ...,
        description="Tipo do erro"
    )

    error_message: str = Field(
        ...,
        description="Mensagem de erro"
    )

    details: dict | None = Field(
        default=None,
        description="Detalhes adicionais"
    )


class HealthResponse(BaseModel):
    """Resposta do health check."""

    status: Literal[
        "healthy",
        "degraded",
        "unhealthy"
    ]

    timestamp: datetime = Field(
        default_factory=datetime.now
    )

    version: str

    services: dict[str, str] = Field(
        description="Status de cada serviço"
    )
