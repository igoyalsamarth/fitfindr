# Initialize configs
from workers.w_ingest import initialize_ingest_worker
from workers.w_ingest.settings import settings

initialize_ingest_worker(
    settings.W_INGEST_BROKER_URL,
    settings.ENV_NAME == "test",
    settings.W_INGEST_QUEUE_NAME,
)
