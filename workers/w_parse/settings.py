from pydantic_settings import BaseSettings, SettingsConfigDict
from exchange import QueueNames


class ParseWorkerSettings(BaseSettings):
    """Parse worker settings loaded from environment variables."""

    ENV_NAME: str = "unset"

    W_PARSE_RELEASE_VERSION: str = "v0.0.1"
    W_PARSE_BROKER_URL: str = "amqp://localhost:5672"
    W_PARSE_QUEUE_NAME: str = QueueNames.PARSE
    PROJECT_NAME: str = "W Parse"
    PROJECT_ID: str = "w_parse"

    MONGO_DATABASE_URI: str | None = "mongodb://mongo:27017"

    # Pydantic configuration
    model_config = SettingsConfigDict(case_sensitive=True, env_nested_delimiter="__")


settings = ParseWorkerSettings()
