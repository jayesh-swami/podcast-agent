import logging

from sqlalchemy import func, select, update

from podcast_agent.api.db.models import Episode
from podcast_agent.api.db.session import SessionLocal
from podcast_agent.common.enums import EpisodeStatus
from podcast_agent.common.storage import AudioStorage
from podcast_agent.tts import fakes, gnani
from podcast_agent.tts.chunks import split_script
from podcast_agent.tts.settings import settings

logger = logging.getLogger("tts")

synthesize = fakes.synthesize if settings.providers == "fake" else gnani.synthesize
storage = AudioStorage(settings)


def handle(episode_id: int) -> None:
    """Turn the episode's script into one mp3 in storage and mark the episode ready."""
    with SessionLocal() as session:
        row = session.execute(
            select(Episode.status, Episode.script, Episode.audio_key).where(
                Episode.id == episode_id
            )
        ).one_or_none()
    if row is None or row.status != EpisodeStatus.PENDING or row.audio_key is not None:
        return  # deleted, failed, or a redelivery of one already done
    if row.script is None:
        return  # not researched yet; the scheduler sends it to research

    key = f"episodes/{episode_id}.mp3"
    try:
        chunks = split_script(row.script)
        audio = b"".join(synthesize(chunk) for chunk in chunks)
        storage.put_mp3(key, audio)  # same key on a retry, so it overwrites, never duplicates
    except Exception as exc:
        _save_error(episode_id, exc)
        raise
    with SessionLocal() as session:
        session.execute(
            update(Episode)
            .where(Episode.id == episode_id, Episode.audio_key.is_(None))
            .values(audio_key=key, status=EpisodeStatus.READY, ready_at=func.now(), error=None)
        )
        session.commit()
    logger.info("episode %d: %d chunks, %d bytes of mp3", episode_id, len(chunks), len(audio))


def _save_error(episode_id: int, exc: Exception) -> None:
    """Shown on the episode page; the scheduler retries the episode later."""
    with SessionLocal() as session:
        session.execute(
            update(Episode).where(Episode.id == episode_id).values(error=f"TTS: {exc}"[:500])
        )
        session.commit()
