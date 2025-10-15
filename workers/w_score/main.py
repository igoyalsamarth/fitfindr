# Initialize configs
from workers.w_score import initialize_score_worker
from workers.w_score.settings import settings


initialize_score_worker(
    settings.W_SCORE_BROKER_URL,
    settings.ENV_NAME == "test",
    settings.W_SCORE_QUEUE_NAME,
)
