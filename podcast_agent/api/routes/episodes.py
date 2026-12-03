from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response

from podcast_agent.api.db.repositories import EpisodeRepository
from podcast_agent.api.dependencies import CurrentUser, DbSession, get_storage
from podcast_agent.api.schema import EpisodeDetail, EpisodeSummary
from podcast_agent.common.storage import AudioStorage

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
) -> Response:
    """The mp3, read from the private bucket after the ownership check."""
    episode = EpisodeRepository(session).get_for_user(episode_id, user.id)
    if episode is None or episode.audio_key is None:
        raise HTTPException(status_code=404, detail="Audio not found")
    return Response(storage.get_mp3(episode.audio_key), media_type="audio/mpeg")
