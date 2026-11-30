
from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # API configuration
    api_url: str = "https://jsonplaceholder.typicode.com/posts"
    api_timeout: float = Field(default=20.0, gt=0)
    api_max_retries: int = Field(default=3, ge=1, le=10)

    # PostgreSQL configuration
    postgres_user: str = "pipeline"
    postgres_password: SecretStr = SecretStr("change_me_locally")
    postgres_db: str = "data_quality"
    postgres_host: str = "localhost"
    postgres_port: int = Field(default=5432, ge=1, le=65535)

    # Pipeline configuration
    log_level: str = "INFO"
    batch_size: int = Field(default=500, gt=0)
    max_invalid_records: int = Field(default=10, ge=0)

    @property
    def database_url(self) -> URL:
        """Build a safely escaped SQLAlchemy database URL."""
        return URL.create(
            drivername="postgresql+psycopg2",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached application settings instance."""
    return Settings()
