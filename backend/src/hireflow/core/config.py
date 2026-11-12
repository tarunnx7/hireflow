from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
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
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
