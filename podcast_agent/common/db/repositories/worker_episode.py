"""Episodes as the workers see them.

Unlike the API's repositories, these methods aren't filtered by user (the workers act
for every user), and each one is its own short transaction, so no database connection
is held while a worker waits seconds for an API.
"""

from dataclasses import dataclass
from datetime import UTC, date, datetime

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session, sessionmaker

from podcast_agent.common.db.models import Briefing, Episode, User
from podcast_agent.common.enums import Category, EpisodeStatus


@dataclass(frozen=True)
class ResearchTask:
    topic: str
    category: Category
    script: str | None  # set already when a redelivery comes after a lost publish


@dataclass(frozen=True)
class EmailTask:
    to: str
    topic: str
    episode_date: date
    script: str


class WorkerEpisodeRepository:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._sessions = session_factory

    # --- research

    def research_task(self, episode_id: int) -> ResearchTask | None:
        """What to research, or None if the episode is gone or no longer pending."""
        with self._sessions() as session:
            row = session.execute(
                select(Episode.status, Episode.script, Briefing.topic, Briefing.category)
                .join(Briefing)
                .where(Episode.id == episode_id)
            ).one_or_none()
        if row is None or row.status != EpisodeStatus.PENDING:
            return None
        return ResearchTask(row.topic, row.category, row.script)

    def save_script(self, episode_id: int, script: str, sources: list[dict]) -> None:
        """Only if no other delivery saved a script first (compare-and-set)."""
        self._update(
            episode_id, Episode.script.is_(None), script=script, sources=sources, error=None
        )

    # --- tts

    def script_to_voice(self, episode_id: int) -> str | None:
        """The script, if the episode is pending, researched and not voiced yet."""
        with self._sessions() as session:
            row = session.execute(
                select(Episode.status, Episode.script, Episode.audio_key).where(
                    Episode.id == episode_id
                )
            ).one_or_none()
        if row is None or row.status != EpisodeStatus.PENDING or row.audio_key is not None:
            return None
        return row.script

    def save_audio(self, episode_id: int, audio_key: str) -> None:
        """Mark the episode ready, once (compare-and-set)."""
        self._update(
            episode_id,
            Episode.audio_key.is_(None),
            audio_key=audio_key,
            status=EpisodeStatus.READY,
            ready_at=func.now(),
            error=None,
        )

    # --- email

    def email_task(self, episode_id: int) -> EmailTask | None:
        """Who to email, or None if the episode is gone, not ready or already emailed."""
        with self._sessions() as session:
            row = session.execute(
                select(
                    Episode.status,
                    Episode.emailed_at,
                    Episode.episode_date,
                    Episode.script,
                    Briefing.topic,
                    User.email,
                )
                .join(Briefing, Episode.briefing_id == Briefing.id)
                .join(User, Briefing.user_id == User.id)
                .where(Episode.id == episode_id)
            ).one_or_none()
        if row is None or row.status != EpisodeStatus.READY or row.emailed_at is not None:
            return None
        return EmailTask(row.email, row.topic, row.episode_date, row.script)

    def mark_emailed(self, episode_id: int) -> None:
        self._update(episode_id, Episode.emailed_at.is_(None), emailed_at=datetime.now(UTC))

    # --- any stage

    def add_step(self, episode_id: int, step: str) -> None:
        """Shown to the user while they wait."""
        self._update(episode_id, steps=func.array_append(Episode.steps, step))

    def save_error(self, episode_id: int, message: str) -> None:
        """Shown on the episode page; the scheduler retries the episode later."""
        self._update(episode_id, error=message[:500])

    def _update(self, episode_id: int, *conditions, **values) -> None:
        with self._sessions() as session:
            session.execute(
                update(Episode).where(Episode.id == episode_id, *conditions).values(**values)
            )
            session.commit()
