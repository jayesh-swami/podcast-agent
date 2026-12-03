"""RabbitMQ: one queue per stage, all dead-lettering into one queue.

Messages carry only the episode id. The state lives in Postgres, so a handler that
runs twice for the same episode sees the work is done and skips it.
"""

import json
import logging
from collections.abc import Callable

import pika
from pika.adapters.blocking_connection import BlockingChannel

from podcast_agent.common.settings import CommonSettings

RESEARCH = "podcast.research"
TTS = "podcast.tts"
EMAIL = "podcast.email"
DEAD = "podcast.dead"

# A message is dead-lettered after this many deliveries. Handlers reject failures
# straight away (see consume), so this only catches a message that keeps crashing
# its worker. Retrying failed episodes is the scheduler's job.
DELIVERY_LIMIT = 3

logger = logging.getLogger(__name__)


def connect(settings: CommonSettings) -> BlockingChannel:
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host=settings.rabbitmq_host,
            port=settings.rabbitmq_port,
            credentials=pika.PlainCredentials(settings.rabbitmq_user, settings.rabbitmq_password),
            # A TTS job blocks the connection for ~30 s; this keeps it from timing out.
            heartbeat=600,
        )
    )
    channel = connection.channel()
    channel.confirm_delivery()  # publish() returns only once the broker has stored it
    declare_queues(channel)
    return channel


def declare_queues(channel: BlockingChannel) -> None:
    channel.queue_declare(DEAD, durable=True, arguments={"x-queue-type": "quorum"})
    for queue in (RESEARCH, TTS, EMAIL):
        channel.queue_declare(
            queue,
            durable=True,
            arguments={
                "x-queue-type": "quorum",
                "x-delivery-limit": DELIVERY_LIMIT,
                "x-dead-letter-exchange": "",  # the default exchange routes by queue name
                "x-dead-letter-routing-key": DEAD,
            },
        )


def publish(channel: BlockingChannel, queue: str, episode_id: int) -> None:
    channel.basic_publish(
        exchange="",
        routing_key=queue,
        body=json.dumps({"episode_id": episode_id}),
        properties=pika.BasicProperties(delivery_mode=pika.DeliveryMode.Persistent),
        mandatory=True,  # raise if no queue takes it
    )


def consume(channel: BlockingChannel, queue: str, handle: Callable[[int], None]) -> None:
    """Run handle(episode_id) for each message, one at a time, forever.

    Ack on success. On an exception, reject without requeue: the message goes to the
    dead-letter queue and the scheduler retries the episode later.
    """

    def on_message(ch: BlockingChannel, method, properties, body: bytes) -> None:
        episode_id = json.loads(body)["episode_id"]
        try:
            handle(episode_id)
        except Exception:
            logger.exception("%s: episode %d failed", queue, episode_id)
            ch.basic_reject(method.delivery_tag, requeue=False)
        else:
            ch.basic_ack(method.delivery_tag)

    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue, on_message)
    logger.info("consuming %s", queue)
    channel.start_consuming()
