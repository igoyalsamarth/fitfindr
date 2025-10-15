from pydantic_settings import BaseSettings, SettingsConfigDict
from exchange import QueueNames


class ScoreWorkerSettings(BaseSettings):
    """Score worker settings loaded from environment variables."""

    ENV_NAME: str = "unset"

    W_SCORE_RELEASE_VERSION: str = "v0.0.1"
    W_SCORE_BROKER_URL: str = "amqp://localhost:5672"
    W_SCORE_QUEUE_NAME: str = QueueNames.SCORE
    PROJECT_NAME: str = "W Score"
    PROJECT_ID: str = "w_score"

    MONGO_DATABASE_URI: str | None = "mongodb://mongo:27017"

    # Pydantic configuration
    model_config = SettingsConfigDict(case_sensitive=True, env_nested_delimiter="__")


settings = ScoreWorkerSettings()
