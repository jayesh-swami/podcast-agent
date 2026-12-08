from datetime import date, datetime

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from podcast_agent.common.db.models.base import AuditMixin, Base
from podcast_agent.common.enums import EpisodeStatus


class Episode(Base, AuditMixin):
    """One day's podcast for a briefing."""

    __tablename__ = "episodes"
    # At most one episode per briefing per day, however often the worker retries.
    __table_args__ = (UniqueConstraint("briefing_id", "episode_date"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    # No separate index: the unique constraint below starts with briefing_id.
    briefing_id: Mapped[int] = mapped_column(ForeignKey("briefings.id", ondelete="CASCADE"))
    episode_date: Mapped[date]  # the local date in the briefing's timezone
    deliver_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))  # when to email it
    status: Mapped[EpisodeStatus] = mapped_column(
        # Store the values ("pending"), not the member names, so SQL reads naturally.
        Enum(
            EpisodeStatus,
            native_enum=False,
            length=16,
            values_callable=lambda e: [m.value for m in e],
        ),
        default=EpisodeStatus.PENDING,
    )
    # What the workers have done so far, in words, for the user who is waiting
    steps: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default="{}")
    script: Mapped[str | None]
    sources: Mapped[list[dict] | None] = mapped_column(JSONB)  # [{title, url, published}]
    audio_key: Mapped[str | None] = mapped_column(String(200))  # object key in the bucket
    error: Mapped[str | None]
    # Times the scheduler re-queued this episode; it gives up at MAX_ATTEMPTS.
    attempts: Mapped[int] = mapped_column(default=0, server_default="0")
    ready_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    email_queued_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    emailed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
