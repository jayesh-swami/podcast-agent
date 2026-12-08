"""The scheduler's three jobs. Each takes a session and the current time, handles up
to BATCH rows in one transaction, commits, and returns (queue, episode id) pairs to
publish. Publishing happens after the commit, so a worker never
gets an id whose row isn't saved yet; if a publish is lost, sweep_stuck re-sends it.
"""

from datetime import datetime, timedelta

from sqlalchemy import and_, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from podcast_agent.common import mq
from podcast_agent.common.db.models import Briefing, Episode
from podcast_agent.common.enums import EpisodeStatus
from podcast_agent.common.schedule import local_date, next_run_at

LEAD_TIME = timedelta(minutes=30)  # start generating this long before the delivery time
STUCK_AFTER = timedelta(minutes=10)  # no progress for this long: queue it again
MAX_ATTEMPTS = 3
BATCH = 500  # rows per transaction; the caller repeats a job until it returns nothing


def queue_due_briefings(session: Session, now: datetime) -> list[tuple[str, int]]:
    """Create the episodes of briefings due within LEAD_TIME, for the research queue,
    and move each briefing to its next day."""
    briefings = session.scalars(
        select(Briefing)
        .where(Briefing.next_run_at <= now + LEAD_TIME)
        .with_for_update(skip_locked=True)  # a second scheduler would skip these rows
        .limit(BATCH)
    ).all()
    new_ids = []
    for b in briefings:
        # The unique (briefing_id, episode_date) makes a second episode for the day a no-op.
        episode_id = session.scalar(
            insert(Episode)
            .values(
                briefing_id=b.id,
                episode_date=local_date(b.next_run_at, b.timezone),
                deliver_at=b.next_run_at,
            )
            .on_conflict_do_nothing(index_elements=["briefing_id", "episode_date"])
            .returning(Episode.id)
        )
        if episode_id is not None:
            new_ids.append(episode_id)
        # After whichever is later, so a scheduler that was down skips missed days
        # instead of making an episode for each of them.
        b.next_run_at = next_run_at(b.daily_time, b.timezone, max(b.next_run_at, now))
    session.commit()
    return [(mq.RESEARCH, episode_id) for episode_id in new_ids]


def queue_emails(session: Session, now: datetime) -> list[tuple[str, int]]:
    """Ready episodes whose delivery time has come, for the email queue. An email
    queued over STUCK_AFTER ago and still not sent is queued again."""
    episodes = session.scalars(
        select(Episode)
        .where(
            Episode.status == EpisodeStatus.READY,
            Episode.emailed_at.is_(None),
            Episode.deliver_at <= now,
            or_(
                Episode.email_queued_at.is_(None),
                and_(
                    Episode.email_queued_at < now - STUCK_AFTER,
                    Episode.attempts < MAX_ATTEMPTS,
                ),
            ),
        )
        .with_for_update(skip_locked=True)
        .limit(BATCH)
    ).all()
    for e in episodes:
        if e.email_queued_at is not None:
            e.attempts += 1
        e.email_queued_at = now
    session.commit()
    return [(mq.EMAIL, e.id) for e in episodes]


def sweep_stuck(session: Session, now: datetime) -> list[tuple[str, int]]:
    """Pending episodes with no progress for STUCK_AFTER: a worker failed or a publish
    was lost. Re-queue each on the stage it's missing, or fail it after MAX_ATTEMPTS."""
    episodes = session.scalars(
        select(Episode)
        .where(Episode.status == EpisodeStatus.PENDING, Episode.updated_at < now - STUCK_AFTER)
        .with_for_update(skip_locked=True)
        .limit(BATCH)
    ).all()
    to_publish = []
    for e in episodes:
        if e.attempts >= MAX_ATTEMPTS:
            e.status = EpisodeStatus.FAILED
            e.error = e.error or f"Gave up after {MAX_ATTEMPTS} attempts"
            continue
        e.attempts += 1  # also bumps updated_at, so it waits STUCK_AFTER again
        to_publish.append((mq.RESEARCH if e.script is None else mq.TTS, e.id))
    session.commit()
    return to_publish
