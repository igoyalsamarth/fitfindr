import dramatiq
import logging
from dramatiq.brokers.rabbitmq import RabbitmqBroker
from dramatiq.middleware.asyncio import AsyncIO
from dramatiq.middleware.current_message import CurrentMessage
from dramatiq.middleware.retries import Retries
from dramatiq.middleware.prometheus import Prometheus
from dramatiq.middleware.time_limit import TimeLimit

from exchange import initialize_exchange, QueueNames, MAIN_EXCHANGE, RoutingKeys

logger = logging.getLogger(__name__)


def initialize_score_worker(
    broker_url: str = "amqp://localhost:5672",
    test_mode: bool = False,
    queue_name: str = QueueNames.SCORE,
):
    """Initialize the score worker with exchange routing.

    Args:
        broker_url: RabbitMQ broker URL
        test_mode: Whether to use stub broker for testing
        queue_name: Name of the queue this worker should consume from
    """
    logger.info("[WORKER] Initializing score worker...")
    middleware = [
        AsyncIO(),
        CurrentMessage(),
        Retries(max_retries=3),
        Prometheus(),
        TimeLimit(time_limit=600000),  # 10 minute timeout
    ]

    broker = RabbitmqBroker(
        url=broker_url, middleware=middleware, confirm_delivery=True  # Ensure messages are delivered
    )

    # Set the broker before importing actors
    dramatiq.set_broker(broker)
    logger.info("[WORKER] Broker set successfully")

    # Import tasks after broker is set to ensure proper actor registration
    import workers.w_score.tasks.score

    # Setup exchange and queues - this is idempotent and safe to call multiple times
    initialize_exchange(broker, worker_queues=[queue_name])

    # Configure broker to only consume from specified queue
    # broker.declare_queue(queue_name)
    # broker.channel.queue_bind(queue=queue_name, exchange=MAIN_EXCHANGE, routing_key=RoutingKeys.SCORE)

    return broker
