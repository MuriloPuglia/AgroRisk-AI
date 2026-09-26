"""
Tratamento global de exceções da API.

Toda falha que chega à borda HTTP é convertida em um ErrorResponse JSON
com o status adequado; nenhuma exceção crua é devolvida ao cliente.
HTTPException mantém o formato padrão do FastAPI ({"detail": ...}).
"""

import oracledb
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from backend.models.response import ErrorResponse
from backend.utils.logger import logger


class ModeloIndisponivelError(Exception):
    """Artefatos do modelo (modelo, encoders ou scaler) ausentes ou corrompidos."""


def _resposta(status_code: int, error_type: str, mensagem: str, details: dict | None = None) -> JSONResponse:
    corpo = ErrorResponse(error_type=error_type, error_message=mensagem, details=details)
    return JSONResponse(status_code=status_code, content=corpo.model_dump(mode="json"))


async def _validacao(request: Request, exc: RequestValidationError) -> JSONResponse:
    erros = [
        {
            "campo": ".".join(str(parte) for parte in erro["loc"] if parte != "body"),
            "mensagem": erro["msg"],
            "tipo": erro["type"],
        }
        for erro in exc.errors()
    ]
    logger.warning(f"Entrada inválida em {request.url.path}: {erros}")
    return _resposta(
        status.HTTP_422_UNPROCESSABLE_ENTITY,
        "ValidationError",
        "Dados de entrada inválidos.",
        {"erros": erros},
    )


async def _valor_invalido(request: Request, exc: ValueError) -> JSONResponse:
    logger.warning(f"Valor inválido em {request.url.path}: {exc}")
    return _resposta(status.HTTP_400_BAD_REQUEST, "ValueError", str(exc))


async def _modelo_indisponivel(request: Request, exc: ModeloIndisponivelError) -> JSONResponse:
    logger.error(f"Modelo indisponível em {request.url.path}: {exc}")
    return _resposta(
        status.HTTP_503_SERVICE_UNAVAILABLE,
        "ModeloIndisponivel",
        "Modelo de previsão indisponível no momento.",
    )


async def _banco_indisponivel(request: Request, exc: oracledb.Error) -> JSONResponse:
    logger.error(f"Falha no Oracle em {request.url.path}: {exc}")
    return _resposta(
        status.HTTP_503_SERVICE_UNAVAILABLE,
        "BancoIndisponivel",
        "Banco de dados indisponível no momento.",
    )


async def _erro_inesperado(request: Request, exc: Exception) -> JSONResponse:
    logger.exception(f"Erro inesperado em {request.url.path}")
    return _resposta(
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        "ErroInterno",
        "Erro interno ao processar a requisição.",
    )


def registrar_handlers(app: FastAPI) -> None:
    app.add_exception_handler(RequestValidationError, _validacao)
    app.add_exception_handler(ValueError, _valor_invalido)
    app.add_exception_handler(ModeloIndisponivelError, _modelo_indisponivel)
    app.add_exception_handler(oracledb.Error, _banco_indisponivel)
    app.add_exception_handler(Exception, _erro_inesperado)
