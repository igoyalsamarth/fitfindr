import dramatiq
from data_pipeline.ingest import IngestData
from exchange import QueueNames


@dramatiq.actor(queue_name=QueueNames.INGEST, actor_name="ingest")
async def ingest(data: str):
    ingester = IngestData()
    await ingester.ingest(data)
