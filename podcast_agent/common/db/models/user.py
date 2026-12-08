from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from podcast_agent.common.db.models.base import AuditMixin, Base


class User(Base, AuditMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True)  # stored lowercased
    password_hash: Mapped[str]
