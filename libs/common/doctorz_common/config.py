from typing import Literal
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class BaseServiceSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(".env", "../../.env"), extra="ignore")

    service_name: str
    app_env: Literal["dev", "test", "prod"] = "dev"
    log_level: str = "INFO"
    internal_token: SecretStr
    redis_url: str = "redis://localhost:6379/0"
    metrics_port: int


class GrpcServiceSettings(BaseServiceSettings):
    grpc_port: int
    database_url: str