from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Response

from podcast_agent.api.dependencies import CurrentUser, DbSession, get_storage
from podcast_agent.api.schema import EpisodeDetail, EpisodeSummary
from podcast_agent.common.db.repositories import EpisodeRepository
from podcast_agent.common.storage import AudioStorage, RangeError

router = APIRouter(prefix="/episodes", tags=["episodes"])


@router.get("")
def list_episodes(user: CurrentUser, session: DbSession) -> list[EpisodeSummary]:
    """The user's 50 newest episodes across all their briefings."""
    episodes = EpisodeRepository(session).list_for_user(user.id)
    return [EpisodeSummary.model_validate(e) for e in episodes]


@router.get("/{episode_id}")
def get_episode(episode_id: int, user: CurrentUser, session: DbSession) -> EpisodeDetail:
    episode = EpisodeRepository(session).get_for_user(episode_id, user.id)
    if episode is None:
        raise HTTPException(status_code=404, detail="Episode not found")
    return EpisodeDetail.model_validate(episode)


@router.get("/{episode_id}/audio", response_class=Response)
def get_episode_audio(
    episode_id: int,
    user: CurrentUser,
    session: DbSession,
    storage: Annotated[AudioStorage, Depends(get_storage)],
    byte_range: Annotated[str | None, Header(alias="Range")] = None,
) -> Response:
    """The mp3, read from the private bucket after the ownership check. Browsers ask for
    parts of it (Range) to jump to a position, and Safari doesn't play without."""
    episode = EpisodeRepository(session).get_for_user(episode_id, user.id)
    if episode is None or episode.audio_key is None:
        raise HTTPException(status_code=404, detail="Audio not found")
    try:
        mp3 = storage.get_mp3(episode.audio_key, byte_range)
    except RangeError:
        raise HTTPException(status_code=416, detail="Past the end of the audio") from None
    headers = {"Accept-Ranges": "bytes"}
    if mp3.content_range:
        headers["Content-Range"] = mp3.content_range
    return Response(
        mp3.data,
        status_code=206 if mp3.content_range else 200,
        headers=headers,
        media_type="audio/mpeg",
    )
