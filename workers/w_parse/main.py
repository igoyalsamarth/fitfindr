# Initialize configs
from workers.w_parse import initialize_parse_worker
from workers.w_parse.settings import settings

initialize_parse_worker(
    settings.W_PARSE_BROKER_URL,
    settings.ENV_NAME == "test",
    settings.W_PARSE_QUEUE_NAME,
)
