"""The scheduler: every INTERVAL_S, queue due work. Run one copy."""

import logging
from datetime import UTC, datetime

from podcast_agent.api.db.session import SessionLocal
from podcast_agent.common import mq
from podcast_agent.common.settings import CommonSettings
from podcast_agent.scheduler.jobs import queue_due_briefings, queue_emails, sweep_stuck

INTERVAL_S = 30

logger = logging.getLogger("scheduler")


def drain(channel, job, now: datetime) -> None:
    """Run a job batch after batch until it has nothing left, publishing as it goes.
    Every handled row leaves the job's query (next_run_at moves on, email_queued_at
    is set, updated_at is bumped), so this ends."""
    total = 0
    while to_publish := job_batch(job, now):
        for queue, episode_id in to_publish:
            mq.publish(channel, queue, episode_id)
        total += len(to_publish)
    if total:
        logger.info("%s: published %d", job.__name__, total)


def job_batch(job, now: datetime) -> list[tuple[str, int]]:
    with SessionLocal() as session:
        return job(session, now)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    logging.getLogger("pika").setLevel(logging.WARNING)  # it logs every connection step
    channel = mq.connect(CommonSettings())
    logger.info("running every %d s", INTERVAL_S)
    while True:
        now = datetime.now(UTC)
        for job in (queue_due_briefings, queue_emails, sweep_stuck):
            drain(channel, job, now)
        channel.connection.sleep(INTERVAL_S)  # pika's sleep keeps the connection alive


if __name__ == "__main__":
    main()
