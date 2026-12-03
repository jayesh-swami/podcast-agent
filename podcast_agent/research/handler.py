import logging

from sqlalchemy import select, update

from podcast_agent.api.db.models import Briefing, Episode
from podcast_agent.api.db.session import SessionLocal
from podcast_agent.common import mq
from podcast_agent.common.enums import EpisodeStatus
from podcast_agent.research import fakes, search, writer
from podcast_agent.research.settings import settings

logger = logging.getLogger("research")

if settings.providers == "fake":
    search_news, write_script = fakes.search, fakes.write_script
else:
    search_news, write_script = search.search, writer.write_script


def handle(episode_id: int) -> str | None:
    """Research the episode's topic and write its script. Returns the TTS queue, where
    the consumer passes the episode on."""
    with SessionLocal() as session:
        row = session.execute(
            select(Episode.status, Episode.script, Briefing.topic, Briefing.category)
            .join(Briefing)
            .where(Episode.id == episode_id)
        ).one_or_none()
    if row is None or row.status != EpisodeStatus.PENDING:
        return None  # deleted with its briefing, or already done or failed
    if row.script is None:
        try:
            sources = search_news(row.topic, row.category)
            script = write_script(row.topic, sources)
        except Exception as exc:
            _save_error(episode_id, exc)
            raise
        with SessionLocal() as session:
            # Only if no other delivery saved a script first (compare-and-set)
            session.execute(
                update(Episode)
                .where(Episode.id == episode_id, Episode.script.is_(None))
                .values(
                    script=script,
                    sources=[{k: s[k] for k in ("title", "url", "published")} for s in sources],
                    error=None,
                )
            )
            session.commit()
        logger.info("episode %d: script of %d characters", episode_id, len(script))
    # Also when the script already existed: a redelivery after a lost publish
    return mq.TTS


def _save_error(episode_id: int, exc: Exception) -> None:
    """Shown on the episode page; the scheduler retries the episode later."""
    with SessionLocal() as session:
        session.execute(
            update(Episode).where(Episode.id == episode_id).values(error=f"Research: {exc}"[:500])
        )
        session.commit()
