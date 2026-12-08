from collections.abc import Iterator
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from podcast_agent.api.constants import SESSION_COOKIE
from podcast_agent.api.security import user_id_from_token
from podcast_agent.common.db.models import User
from podcast_agent.common.db.repositories import UserRepository
from podcast_agent.common.db.session import SessionLocal
from podcast_agent.common.storage import AudioStorage


def get_db_session() -> Iterator[Session]:
    # A sync generator dependency, so FastAPI opens and closes it in its
    # thread pool. Anything not committed by the endpoint is rolled back.
    with SessionLocal() as session:
        yield session


def get_storage(request: Request) -> AudioStorage:
    return request.app.state.storage


DbSession = Annotated[Session, Depends(get_db_session)]


def get_current_user(
    session: DbSession,
    token: Annotated[str | None, Cookie(alias=SESSION_COOKIE)] = None,
) -> User:
    user_id = user_id_from_token(token) if token else None
    user = UserRepository(session).get(user_id) if user_id else None
    if user is None:
        raise HTTPException(status_code=401, detail="Not signed in")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
