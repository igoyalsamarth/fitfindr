import dramatiq
import logging
from data_pipeline.embed import EmbedData
from exchange.routing import route_to_score
from exchange import QueueNames

logger = logging.getLogger(__name__)
logger.info("[ACTOR] Registering embed actor...")

# Get the broker to verify registration
broker = dramatiq.get_broker()
if broker is None:
    logger.error("[ACTOR] No broker set when registering embed actor!")


@dramatiq.actor(queue_name=QueueNames.EMBED, actor_name="embed")
async def embed(data: str):
    embedder = EmbedData()
    embedded_data = await embedder.embed(data)

    route_to_score(embedded_data)
