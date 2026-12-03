import logging
from datetime import UTC, datetime

from sqlalchemy import select, update

from podcast_agent.api.db.models import Briefing, Episode, User
from podcast_agent.api.db.session import SessionLocal
from podcast_agent.common.enums import EpisodeStatus
from podcast_agent.mailer.settings import settings
from podcast_agent.mailer.smtp import send

logger = logging.getLogger("mailer")


def handle(episode_id: int) -> None:
    """Email the episode's owner a link to it, once."""
    with SessionLocal() as session:
        row = session.execute(
            select(
                Episode.status, Episode.emailed_at, Episode.episode_date, Briefing.topic, User.email
            )
            .join(Briefing, Episode.briefing_id == Briefing.id)
            .join(User, Briefing.user_id == User.id)
            .where(Episode.id == episode_id)
        ).one_or_none()
    if row is None or row.status != EpisodeStatus.READY or row.emailed_at is not None:
        return  # deleted, not ready, or a redelivery of one already sent

    link = f"{settings.app_url}/episodes/{episode_id}"
    send(
        to=row.email,
        subject=f"Your briefing is ready: {row.topic}",
        body=(
            f'Your five-minute briefing on "{row.topic}" for {row.episode_date} is ready.\n\n'
            f"Listen here: {link}\n"
        ),
    )
    with SessionLocal() as session:
        # If the worker dies between sending and this commit, the email goes out twice
        # on retry: at least once, like every stage here.
        session.execute(
            update(Episode)
            .where(Episode.id == episode_id, Episode.emailed_at.is_(None))
            .values(emailed_at=datetime.now(UTC))
        )
        session.commit()
    logger.info("episode %d: emailed", episode_id)
