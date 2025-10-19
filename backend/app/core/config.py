from functools import lru_cache
from typing import List

from pydantic import AnyHttpUrl, BaseSettings, Field, validator


class Settings(BaseSettings):
    project_name: str = "AIDEA API"
    api_v1_prefix: str = "/api/v1"

    secret_key: str = Field(..., env="SECRET_KEY")
    access_token_expire_minutes: int = 60 * 24
    algorithm: str = "HS256"

    database_host: str = Field("db", env="POSTGRES_HOST")
    database_port: int = Field(5432, env="POSTGRES_PORT")
    database_user: str = Field("postgres", env="POSTGRES_USER")
    database_password: str = Field("postgres", env="POSTGRES_PASSWORD")
    database_name: str = Field("aidea", env="POSTGRES_DB")

    backend_cors_origins: List[AnyHttpUrl] = Field(default_factory=list, env="BACKEND_CORS_ORIGINS")

    class Config:
        case_sensitive = True

    @validator("backend_cors_origins", pre=True)
    def assemble_cors_origins(cls, value: str | List[str]):  # noqa: N805
        if isinstance(value, str) and not value.startswith("["):
            return [origin.strip() for origin in value.split(",") if origin]
        return value

    @property
    def sqlalchemy_database_uri(self) -> str:
        return (
            f"postgresql+psycopg2://{self.database_user}:{self.database_password}"
            f"@{self.database_host}:{self.database_port}/{self.database_name}"
        )


@lru_cache()
def get_settings() -> Settings:
    return Settings()
