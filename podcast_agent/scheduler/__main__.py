"""The scheduler: every INTERVAL_S, queue due work. Run one copy."""

import asyncio
import logging
from datetime import UTC, datetime

from podcast_agent.common import mq
from podcast_agent.common.db.session import SessionLocal
from podcast_agent.common.settings import CommonSettings
from podcast_agent.scheduler.jobs import queue_due_briefings, queue_emails, sweep_stuck

INTERVAL_S = 30

logger = logging.getLogger("scheduler")


def job_batch(job, now: datetime) -> list[tuple[str, int]]:
    with SessionLocal() as session:
        return job(session, now)


async def drain(channel, job, now: datetime) -> None:
    """Run a job batch after batch until it has nothing left, publishing as it goes.
    Every handled row leaves the job's query (next_run_at moves on, email_queued_at
    is set, updated_at is bumped), so this ends."""
    total = 0
    while to_publish := await asyncio.to_thread(job_batch, job, now):
        # All of a batch at once, so the broker confirms them together, not one by one
        await asyncio.gather(*(mq.publish(channel, q, episode_id) for q, episode_id in to_publish))
        total += len(to_publish)
    if total:
        logger.info("%s: published %d", job.__name__, total)


async def main() -> None:
    channel = await mq.connect(CommonSettings())
    logger.info("running every %d s", INTERVAL_S)
    while True:
        now = datetime.now(UTC)
        for job in (queue_due_briefings, queue_emails, sweep_stuck):
            await drain(channel, job, now)
        await asyncio.sleep(INTERVAL_S)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    asyncio.run(main())
