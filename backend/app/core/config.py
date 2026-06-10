from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "NeuroDrive"
    environment: str = "development"
    database_url: str = "postgresql+psycopg://neurodrive:neurodrive@localhost:5432/neurodrive"
    jwt_secret: str = Field(default="change-me-in-production", min_length=16)
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24
    frontend_origin: str = "http://localhost:5173"
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    upload_dir: str = "uploads"
    stripe_secret_key: str | None = None
    stripe_webhook_secret: str | None = None
    seed_admin_email: str = "admin@neurodrive.local"
    seed_admin_password: str = "AdminPass123!"
    redis_url: str = "redis://redis:6379/0"
    celery_broker_url: str = "amqp://guest:guest@rabbitmq:5672//"
    celery_result_backend: str = "redis://redis:6379/1"
    elasticsearch_url: str = "http://elasticsearch:9200"
    s3_endpoint_url: str = "http://minio:9000"
    s3_access_key: str = "neurodrive"
    s3_secret_key: str = "neurodrive-secret"
    s3_bucket: str = "neurodrive-assets"
    sentry_dsn: str | None = None

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
