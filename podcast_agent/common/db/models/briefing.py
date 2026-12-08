from datetime import datetime, time

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from podcast_agent.common.db.models.base import AuditMixin, Base

MAX_TOPIC_LENGTH = 500


class Briefing(Base, AuditMixin):
    """A topic a user wants an episode on every day at daily_time (in their timezone)."""

    __tablename__ = "briefings"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    topic: Mapped[str] = mapped_column(String(MAX_TOPIC_LENGTH))
    daily_time: Mapped[time]
    timezone: Mapped[str] = mapped_column(String(64))  # IANA name, e.g. Asia/Kolkata
    # When the worker should make the next episode. Stored so the worker only needs
    # WHERE next_run_at <= now(); it moves it forward a day when it starts one.
    next_run_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
