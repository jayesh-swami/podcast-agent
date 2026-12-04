from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

ROOT = Path(__file__).resolve().parents[2]


class CommonSettings(BaseSettings):
    """What every service needs: Postgres and audio storage. Services subclass this."""

    # extra="ignore": the shared .env also holds the other services' variables.
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")

    postgres_user: str
    postgres_password: str
    postgres_db: str
    postgres_host: str
    postgres_port: int

    s3_endpoint_url: str
    s3_access_key: str
    s3_secret_key: str
    s3_bucket: str
    s3_region: str = "us-east-1"

    rabbitmq_user: str
    rabbitmq_password: str
    rabbitmq_host: str
    rabbitmq_port: int

    # Messages a worker process handles at once (RabbitMQ prefetch, one thread each).
    concurrency: int = 1
    # Workers: fakes instead of Tavily, the LLM, Gnani TTS and Gmail, after the measured
    # delays. For load tests and local development, no API calls or cost.
    fake_apis: bool = False

    @property
    def database_url(self) -> URL:
        return URL.create(
            "postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password,
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )
