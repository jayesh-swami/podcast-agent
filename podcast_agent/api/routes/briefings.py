from fastapi import APIRouter, HTTPException

from podcast_agent.api.constants import MAX_BRIEFINGS_PER_USER
from podcast_agent.api.db.repositories import BriefingRepository, EpisodeRepository
from podcast_agent.api.dependencies import CurrentUser, DbSession
from podcast_agent.api.schema import BriefingCreate, BriefingOut, EpisodeSummary

router = APIRouter(prefix="/briefings", tags=["briefings"])


@router.post("", status_code=201)
def create_briefing(req: BriefingCreate, user: CurrentUser, session: DbSession) -> BriefingOut:
    repo = BriefingRepository(session)
    # Two parallel requests could both pass this check and make a 4th. Acceptable
    # for a cost guard; a hard limit would need a lock on the user row.
    if repo.count_for_user(user.id) >= MAX_BRIEFINGS_PER_USER:
        raise HTTPException(
            status_code=409,
            detail=f"You've used all {MAX_BRIEFINGS_PER_USER} of your briefings. "
            "Delete one to add a new topic.",
        )
    briefing = repo.add(user.id, req.topic, req.category, req.daily_time, req.timezone)
    session.commit()
    return BriefingOut.model_validate(briefing)


@router.get("")
def list_briefings(user: CurrentUser, session: DbSession) -> list[BriefingOut]:
    return [
        BriefingOut.model_validate(b) for b in BriefingRepository(session).list_for_user(user.id)
    ]


@router.get("/{briefing_id}")
def get_briefing(briefing_id: int, user: CurrentUser, session: DbSession) -> BriefingOut:
    briefing = BriefingRepository(session).get_for_user(briefing_id, user.id)
    if briefing is None:  # also when it's another user's: don't reveal it exists
        raise HTTPException(status_code=404, detail="Briefing not found")
    return BriefingOut.model_validate(briefing)


@router.get("/{briefing_id}/episodes")
def list_briefing_episodes(
    briefing_id: int, user: CurrentUser, session: DbSession
) -> list[EpisodeSummary]:
    """The briefing's episodes, newest first."""
    if BriefingRepository(session).get_for_user(briefing_id, user.id) is None:
        raise HTTPException(status_code=404, detail="Briefing not found")
    episodes = EpisodeRepository(session).list_for_briefing(briefing_id, user.id)
    return [EpisodeSummary.model_validate(e) for e in episodes]


@router.delete("/{briefing_id}", status_code=204)
def delete_briefing(briefing_id: int, user: CurrentUser, session: DbSession) -> None:
    """Deletes its episodes too. Their mp3s stay in the bucket (see README)."""
    repo = BriefingRepository(session)
    briefing = repo.get_for_user(briefing_id, user.id)
    if briefing is None:  # also when it's another user's: don't reveal it exists
        raise HTTPException(status_code=404, detail="Briefing not found")
    repo.delete(briefing)
    session.commit()
