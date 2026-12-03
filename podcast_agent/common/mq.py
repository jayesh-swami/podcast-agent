"""RabbitMQ: one queue per stage, all dead-lettering into one queue.

Messages carry only the episode id. The state lives in Postgres, so a handler that
runs twice for the same episode sees the work is done and skips it.

Async (aio-pika), so one process keeps `concurrency` messages in flight. The handlers
stay plain blocking functions (sync SQLAlchemy and httpx) and run in a thread each.
"""

import asyncio
import json
import logging
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

import aio_pika
from aio_pika.abc import AbstractChannel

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


async def connect(settings: CommonSettings) -> AbstractChannel:
    connection = await aio_pika.connect_robust(
        host=settings.rabbitmq_host,
        port=settings.rabbitmq_port,
        login=settings.rabbitmq_user,
        password=settings.rabbitmq_password,
    )
    channel = await connection.channel()  # publisher confirms on: publish waits for the broker
    await declare_queues(channel)
    return channel


async def declare_queues(channel: AbstractChannel) -> None:
    await channel.declare_queue(DEAD, durable=True, arguments={"x-queue-type": "quorum"})
    for queue in (RESEARCH, TTS, EMAIL):
        await channel.declare_queue(
            queue,
            durable=True,
            arguments={
                "x-queue-type": "quorum",
                "x-delivery-limit": DELIVERY_LIMIT,
                "x-dead-letter-exchange": "",  # the default exchange routes by queue name
                "x-dead-letter-routing-key": DEAD,
            },
        )


async def publish(channel: AbstractChannel, queue: str, episode_id: int) -> None:
    await channel.default_exchange.publish(
        aio_pika.Message(
            json.dumps({"episode_id": episode_id}).encode(),
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        ),
        routing_key=queue,  # mandatory by default: raises if no queue takes it
    )


async def consume(
    settings: CommonSettings, queue: str, handle: Callable[[int], str | None]
) -> None:
    """Run handle(episode_id) for each message, `settings.concurrency` at a time, forever.

    handle may return the next stage's queue; the episode is published there before
    the ack. Ack on success. On an exception, reject without requeue: the message goes
    to the dead-letter queue and the scheduler retries the episode later.
    """
    loop = asyncio.get_running_loop()
    loop.set_default_executor(ThreadPoolExecutor(settings.concurrency))
    channel = await connect(settings)
    await channel.set_qos(prefetch_count=settings.concurrency)

    async def on_message(message: aio_pika.abc.AbstractIncomingMessage) -> None:
        episode_id = json.loads(message.body)["episode_id"]
        try:
            next_queue = await asyncio.to_thread(handle, episode_id)
            if next_queue:
                await publish(channel, next_queue, episode_id)
        except Exception:
            logger.exception("%s: episode %d failed", queue, episode_id)
            await message.reject(requeue=False)
        else:
            await message.ack()

    await (await channel.get_queue(queue)).consume(on_message)
    logger.info("consuming %s, %d at a time", queue, settings.concurrency)
    await asyncio.Future()  # run until the process is stopped
