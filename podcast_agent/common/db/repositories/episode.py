from sqlalchemy import select
from sqlalchemy.orm import Session

from podcast_agent.common.db.models import Briefing, Episode


class EpisodeRepository:
    """Episodes belong to a user through their briefing, so queries join on it."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def _owned_by(self, user_id: int):
        return select(Episode).join(Briefing).where(Briefing.user_id == user_id)

    def list_for_user(self, user_id: int, limit: int = 50) -> list[Episode]:
        query = self._owned_by(user_id).order_by(Episode.id.desc()).limit(limit)
        return list(self.session.scalars(query))

    def list_for_briefing(self, briefing_id: int, user_id: int, limit: int = 100) -> list[Episode]:
        """Newest first."""
        query = (
            self._owned_by(user_id)
            .where(Episode.briefing_id == briefing_id)
            .order_by(Episode.episode_date.desc())
            .limit(limit)
        )
        return list(self.session.scalars(query))

    def get_for_user(self, episode_id: int, user_id: int) -> Episode | None:
        return self.session.scalar(self._owned_by(user_id).where(Episode.id == episode_id))
