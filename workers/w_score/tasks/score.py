import dramatiq
from data_pipeline.score import ScoreData
from exchange.routing import route_to_ingest
from exchange import QueueNames


@dramatiq.actor(queue_name=QueueNames.SCORE, actor_name="score")
async def score(data: str):
    scorer = ScoreData()
    scored_data = await scorer.score(data)

    route_to_ingest(scored_data)
