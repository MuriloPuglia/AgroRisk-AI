"""
Schemas Pydantic para validação de requisições da API.
Define os modelos de entrada com validações automáticas.
"""

from typing import Literal

from pydantic import BaseModel, Field, field_validator

from security.crypto.sensitive_data import validar_input_string


class OperacaoAgricolaRequest(BaseModel):
    """
    Modelo para requisição de previsão de risco de atolamento.

    Todos os campos são validados automaticamente pelo Pydantic.
    """

    # Informações do equipamento
    equipamento: Literal[
        "Trator",
        "Colheitadeira",
        "Pulverizador"
    ] = Field(
        ...,
        description="Tipo de equipamento agrícola"
    )

    peso_equipamento: int = Field(
        ...,
        ge=5000,
        le=15000,
        description="Peso do equipamento em kg"
    )

    tipo_pneu: Literal[
        "padrao",
        "esteira",
        "alta_flutuacao"
    ] = Field(
        ...,
        description="Tipo de pneu do equipamento"
    )

    # Condições climáticas
    chuva_72h: float = Field(
        ...,
        ge=0.0,
        le=150.0,
        description="Chuva acumulada nas últimas 72 horas em mm"
    )

    temperatura: float = Field(
        ...,
        ge=10.0,
        le=45.0,
        description="Temperatura ambiente em °C"
    )

    # Condições do solo
    tipo_solo: Literal[
        "argiloso",
        "franco",
        "arenoso"
    ] = Field(
        ...,
        description="Tipo de solo da área de operação"
    )

    umidade_solo: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Umidade do solo em %"
    )

    # Características do terreno
    declividade: float = Field(
        ...,
        ge=0.0,
        le=30.0,
        description="Declividade do terreno em graus"
    )

    distancia_agua: float = Field(
        ...,
        ge=1.0,
        le=2000.0,
        description="Distância do corpo d'água mais próximo em metros"
    )

    # Informações operacionais
    hora_operacao: int = Field(
        ...,
        ge=6,
        le=18,
        description="Hora do dia da operação (6-18h)"
    )

    historico_atolamentos: int = Field(
        ...,
        ge=0,
        le=20,
        description="Número de atolamentos históricos na área"
    )

    # Metadados opcionais
    fonte_dados: Literal[
        "MANUAL",
        "IOT",
        "API"
    ] = Field(
        default="MANUAL",
        description="Origem dos dados"
    )

    operador_id: str | None = Field(
        default=None,
        description="ID do operador (opcional)"
    )

    gleba_id: str | None = Field(
        default=None,
        description="ID da gleba (opcional)"
    )

    regiao: str | None = Field(
        default=None,
        description="Região da operação no formato Cidade/UF (opcional)"
    )

    @field_validator("operador_id", "gleba_id", "regiao")
    @classmethod
    def sanitizar_textos(cls, v: str | None) -> str | None:
        if v is None:
            return v
        valido, resultado = validar_input_string(v, max_length=64)
        if not valido:
            raise ValueError(resultado)
        return resultado

    @field_validator("chuva_72h")
    @classmethod
    def validar_chuva(cls, v: float) -> float:
        """Valida valores extremos de chuva."""
        if v > 120:
            # Valores muito altos podem indicar erro de sensor.
            pass

        return v

    model_config = {
        "json_schema_extra": {
            "example": {
                "equipamento": "Colheitadeira",
                "peso_equipamento": 12000,
                "tipo_pneu": "padrao",
                "chuva_72h": 85.5,
                "temperatura": 28.0,
                "tipo_solo": "argiloso",
                "umidade_solo": 78.5,
                "declividade": 8.5,
                "distancia_agua": 150.0,
                "hora_operacao": 14,
                "historico_atolamentos": 3,
                "fonte_dados": "IOT",
                "operador_id": "OP-001",
                "gleba_id": "GL-045",
                "regiao": "Sorriso/MT"
            }
        }
    }