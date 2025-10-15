# Initialize configs
from workers.w_embed import initialize_embed_worker
from workers.w_embed.settings import settings

initialize_embed_worker(
    settings.W_EMBED_BROKER_URL,
    settings.ENV_NAME == "test",
    settings.W_EMBED_QUEUE_NAME,
)
