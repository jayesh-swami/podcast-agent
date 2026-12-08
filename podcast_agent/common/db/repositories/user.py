from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from podcast_agent.common.db.models import User


class UserRepository:
    """Repositories don't commit; the caller owns the transaction."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, email: str, password_hash: str) -> User:
        user = User(email=email.lower(), password_hash=password_hash)
        self.session.add(user)
        return user

    def count_created_since(self, since: datetime) -> int:
        return self.session.scalar(
            select(func.count()).select_from(User).where(User.created_at >= since)
        )

    def get(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        return self.session.scalar(select(User).where(User.email == email.lower()))
