import dramatiq
import logging
from data_pipeline.normalize import NormalizeData
from exchange.routing import route_to_embed
from exchange import QueueNames

logger = logging.getLogger(__name__)
logger.info("[ACTOR] Registering normalize actor...")

# Get the broker to verify registration
broker = dramatiq.get_broker()
if broker is None:
    logger.error("[ACTOR] No broker set when registering normalize actor!")


@dramatiq.actor(queue_name=QueueNames.NORMALIZE, actor_name="normalize")
async def normalize(data: str):
    normalizer = NormalizeData()
    normalized_data = await normalizer.normalize(data)

    route_to_embed(normalized_data)
