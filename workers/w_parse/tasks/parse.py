import dramatiq
from data_pipeline.parse.parse import ParseData
from exchange.routing import route_to_normalize
from exchange import QueueNames
import json


@dramatiq.actor(queue_name=QueueNames.PARSE, actor_name="parse")
async def parse(data: str):
    parser = ParseData()
    parsed_data = await parser.parse(data)
    route_to_normalize(json.dumps(parsed_data))
