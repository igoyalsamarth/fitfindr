from pydantic_settings import BaseSettings, SettingsConfigDict
from exchange import QueueNames


class EmbedWorkerSettings(BaseSettings):
    """Embed worker settings loaded from environment variables."""

    ENV_NAME: str = "unset"

    W_EMBED_RELEASE_VERSION: str = "v0.0.1"
    W_EMBED_BROKER_URL: str = "amqp://localhost:5672"
    W_EMBED_QUEUE_NAME: str = QueueNames.EMBED
    PROJECT_NAME: str = "W Embed"
    PROJECT_ID: str = "w_embed"

    MONGO_DATABASE_URI: str | None = "mongodb://mongo:27017"

    # Pydantic configuration
    model_config = SettingsConfigDict(case_sensitive=True, env_nested_delimiter="__")


settings = EmbedWorkerSettings()
