from datetime import UTC, datetime, time

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from podcast_agent.common.db.models import Briefing
from podcast_agent.common.enums import Category
from podcast_agent.common.schedule import next_run_at


class BriefingRepository:
    """Every method takes the user's id, so one user can never reach another's briefings."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def add(
        self, user_id: int, topic: str, category: Category, daily_time: time, timezone: str
    ) -> Briefing:
        briefing = Briefing(
            user_id=user_id,
            topic=topic,
            category=category,
            daily_time=daily_time,
            timezone=timezone,
            next_run_at=next_run_at(daily_time, timezone, datetime.now(UTC)),
        )
        self.session.add(briefing)
        return briefing

    def count_for_user(self, user_id: int) -> int:
        return self.session.scalar(
            select(func.count()).select_from(Briefing).where(Briefing.user_id == user_id)
        )

    def list_for_user(self, user_id: int) -> list[Briefing]:
        query = select(Briefing).where(Briefing.user_id == user_id).order_by(Briefing.id.desc())
        return list(self.session.scalars(query))

    def get_for_user(self, briefing_id: int, user_id: int) -> Briefing | None:
        return self.session.scalar(
            select(Briefing).where(Briefing.id == briefing_id, Briefing.user_id == user_id)
        )

    def delete(self, briefing: Briefing) -> None:
        self.session.delete(briefing)
