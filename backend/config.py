"""
Configurações centralizadas da aplicação AgroRisk AI.

As configurações podem ser carregadas de variáveis de ambiente
ou de um arquivo .env quando ele estiver disponível.
"""

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


# Diretório raiz do projeto AgroRisk-AI
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Configurações da aplicação."""

    # Banco de dados Oracle
    oracle_user: str | None = Field(default=None)
    oracle_password: str | None = Field(default=None)
    oracle_dsn: str | None = Field(default=None)
    oracle_pool_min: int = Field(default=2)
    oracle_pool_max: int = Field(default=10)
    oracle_tentativas: int = Field(default=3)
    oracle_timeout_segundos: int = Field(default=5)
    oracle_pausa_apos_falha_segundos: int = Field(default=60)

    # API
    api_title: str = Field(default="AgroRisk AI API")
    api_version: str = Field(default="1.0.0")
    api_host: str = Field(default="0.0.0.0")
    api_port: int = Field(default=8000)
    api_base_url: str = Field(default="http://127.0.0.1:8000")
    log_level: str = Field(default="INFO")

    # Caminhos dos modelos de Machine Learning
    model_path: Path = Field(
        default=BASE_DIR / "models" / "random_forest_agrorisk.pkl"
    )

    encoders_path: Path = Field(
        default=BASE_DIR / "models" / "label_encoders.pkl"
    )

    scaler_path: Path = Field(
        default=BASE_DIR / "models" / "scaler.pkl"
    )

    # Histórico usado quando o Oracle está offline
    historico_local_path: Path = Field(
        default=BASE_DIR / "data" / "historico" / "operacoes_offline.csv"
    )

    model_config = SettingsConfigDict(
        env_file=[str(BASE_DIR / ".env"), ".env"],
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )
    
    # Segurança
    jwt_secret_key: str = Field(
        default="agrorisk-jwt-secret-key-2024-fiap-sompo-enterprise-challenge-sprint3"
    )
    encryption_key: str = Field(
        default="MDEyMzQ1Njc4OWFiY2RlZjAxMjM0NTY3ODlhYmNkZWY="
    )


# Instância global das configurações
settings = Settings()
