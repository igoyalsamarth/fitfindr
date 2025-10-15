"""
Exchange setup and configuration for RabbitMQ routing between workers.
This module handles the setup of exchanges and routing patterns for the worker pipeline.
"""

from dataclasses import dataclass
from dramatiq.brokers.rabbitmq import RabbitmqBroker

# Exchange names
MAIN_EXCHANGE = "distum.main"


# Routing keys for different stages
class RoutingKeys:
    PARSE = "task.parse"
    NORMALIZE = "task.normalize"
    EMBED = "task.embed"
    SCORE = "task.score"
    INGEST = "task.ingest"


# Queue names
class QueueNames:
    PARSE = "parse_queue"
    NORMALIZE = "normalize_queue"
    EMBED = "embed_queue"
    SCORE = "score_queue"
    INGEST = "ingest_queue"


@dataclass
class QueueBinding:
    queue_name: str
    routing_key: str
    exchange_name: str = MAIN_EXCHANGE


def _setup_exchange(broker: RabbitmqBroker):
    """Setup the main topic exchange for routing messages between workers."""

    broker.channel.exchange_declare(exchange=MAIN_EXCHANGE, exchange_type="topic")


def _setup_bindings(broker: RabbitmqBroker, worker_queues: list[str]):
    for queue_name in worker_queues:
        broker.declare_queue(queue_name, ensure=True)
        QUEUE_TO_ROUTING_KEY = {
            QueueNames.PARSE: RoutingKeys.PARSE,
            QueueNames.NORMALIZE: RoutingKeys.NORMALIZE,
            QueueNames.EMBED: RoutingKeys.EMBED,
            QueueNames.SCORE: RoutingKeys.SCORE,
            QueueNames.INGEST: RoutingKeys.INGEST,
        }
        routing_key = QUEUE_TO_ROUTING_KEY[queue_name]
        broker.channel.queue_bind(queue=queue_name, exchange=MAIN_EXCHANGE, routing_key=routing_key)


def initialize_exchange(broker: RabbitmqBroker, worker_queues: list[str]) -> None:
    """Initialize the exchange and queue setup.

    This function sets up the exchange and queues for both test and production modes.
    It should be called once when initializing each worker to ensure the required
    infrastructure exists.

    Args:
        broker: The broker instance to configure (can be RabbitmqBroker)
        worker_queues: The list of queues to setup
    """
    _setup_exchange(broker)
    _setup_bindings(broker, worker_queues)
