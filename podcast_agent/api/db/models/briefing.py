from datetime import datetime, time

from sqlalchemy import DateTime, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from podcast_agent.api.constants import MAX_TOPIC_LENGTH
from podcast_agent.api.db.models.base import AuditMixin, Base
from podcast_agent.common.enums import Category


class Briefing(Base, AuditMixin):
    """A topic a user wants an episode on every day at daily_time (in their timezone)."""

    __tablename__ = "briefings"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    topic: Mapped[str] = mapped_column(String(MAX_TOPIC_LENGTH))
    category: Mapped[Category] = mapped_column(
        # Values ("news"), not member names, like Episode.status
        Enum(
            Category, native_enum=False, length=16, values_callable=lambda e: [m.value for m in e]
        ),
        default=Category.GENERAL,
        server_default=Category.GENERAL.value,  # for briefings made before this column
    )
    daily_time: Mapped[time]
    timezone: Mapped[str] = mapped_column(String(64))  # IANA name, e.g. Asia/Kolkata
    # When the worker should make the next episode. Stored so the worker only needs
    # WHERE next_run_at <= now(); it moves it forward a day when it starts one.
    next_run_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
