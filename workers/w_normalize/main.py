# Initialize configs
from workers.w_normalize import initialize_normalize_worker
from workers.w_normalize.settings import settings

initialize_normalize_worker(
    settings.W_NORMALIZE_BROKER_URL,
    settings.ENV_NAME == "test",
    settings.W_NORMALIZE_QUEUE_NAME,
)
