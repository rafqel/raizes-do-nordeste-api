"""Configurações centralizadas da aplicação.

Carrega variáveis de ambiente via Pydantic Settings (RNF10 - versionamento e
parametrização por ambiente) e concentra parâmetros de segurança (RNF05).
"""
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """Parâmetros de runtime da API.

    DATABASE_URL: string de conexão assíncrona com PostgreSQL.
    SECRET_KEY / ALGORITHM: assinatura de tokens JWT (RNF05).
    ACCESS_TOKEN_EXPIRE_MINUTES: tempo de vida do token de acesso.
    """
    
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()