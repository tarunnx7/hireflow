from pathlib import Path
from typing import Self

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
    # Application
    APP_ENV: str = "development"
    DEBUG: bool = False

    # Database
    MYSQL_ROOT_PASSWORD: str
    MYSQL_PASSWORD: str
    MYSQL_DATABASE: str = "hireflow"
    MYSQL_USER: str = "hireflow_user"
    MYSQL_HOST: str = "localhost"
    MYSQL_PORT: int = 3306

    # Authentication
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=15, gt=0)
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, gt=0)

    # CORS
    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    # Trusted hosts
    TRUSTED_HOSTS: list[str] = [
        "localhost",
        "127.0.0.1",
        "testserver",
    ]

    # Resume storage
    RESUME_STORAGE_PATH: Path = PROJECT_ROOT / "storage" / "resumes"
    MAX_RESUME_SIZE_MB: int = Field(default=10, gt=0)

    @model_validator(mode="after")
    def validate_production_settings(self) -> Self:
        if self.APP_ENV.lower() == "production":
            if len(self.JWT_SECRET_KEY) < 32:
                raise ValueError(
                    "JWT_SECRET_KEY must contain at least 32 characters in production."
                )

            if "*" in self.CORS_ORIGINS:
                raise ValueError("Wildcard CORS origins are not allowed in production.")

            if not self.CORS_ORIGINS:
                raise ValueError(
                    "At least one CORS origin must be configured in production."
                )

            if not self.TRUSTED_HOSTS or "*" in self.TRUSTED_HOSTS:
                raise ValueError("Explicit trusted hosts are required in production.")

        return self

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
