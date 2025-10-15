from pydantic_settings import BaseSettings, SettingsConfigDict
from exchange import QueueNames


class IngestWorkerSettings(BaseSettings):
    """Ingest worker settings loaded from environment variables."""

    ENV_NAME: str = "unset"

    W_INGEST_RELEASE_VERSION: str = "v0.0.1"
    W_INGEST_BROKER_URL: str = "amqp://localhost:5672"
    W_INGEST_QUEUE_NAME: str = QueueNames.INGEST
    PROJECT_NAME: str = "W Ingest"
    PROJECT_ID: str = "w_ingest"

    MONGO_DATABASE_URI: str | None = "mongodb://mongo:27017"

    # Pydantic configuration
    model_config = SettingsConfigDict(case_sensitive=True, env_nested_delimiter="__")


settings = IngestWorkerSettings()
