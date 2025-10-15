from pydantic_settings import BaseSettings, SettingsConfigDict
from exchange import QueueNames


class NormalizeWorkerSettings(BaseSettings):
    """Normalize worker settings loaded from environment variables."""

    ENV_NAME: str = "unset"

    W_NORMALIZE_RELEASE_VERSION: str = "v0.0.1"
    W_NORMALIZE_BROKER_URL: str = "amqp://localhost:5672"
    W_NORMALIZE_QUEUE_NAME: str = QueueNames.NORMALIZE
    PROJECT_NAME: str = "W Normalize"
    PROJECT_ID: str = "w_normalize"

    MONGO_DATABASE_URI: str | None = "mongodb://mongo:27017"

    # Pydantic configuration
    model_config = SettingsConfigDict(case_sensitive=True, env_nested_delimiter="__")


settings = NormalizeWorkerSettings()
