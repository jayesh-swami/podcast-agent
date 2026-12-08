from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, Response
from sqlalchemy.exc import IntegrityError

from podcast_agent.api.constants import MAX_SIGNUPS_PER_DAY
from podcast_agent.api.dependencies import CurrentUser, DbSession
from podcast_agent.api.schema import Credentials, UserOut
from podcast_agent.api.security import (
    clear_session_cookie,
    hash_password,
    set_session_cookie,
    verify_password,
)
from podcast_agent.common.db.repositories import UserRepository

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", status_code=201)
def signup(creds: Credentials, session: DbSession, response: Response) -> UserOut:
    repo = UserRepository(session)
    # Days in UTC. Like the briefing cap, two parallel requests could both pass.
    midnight = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
    if repo.count_created_since(midnight) >= MAX_SIGNUPS_PER_DAY:
        raise HTTPException(
            status_code=429,
            detail=f"All {MAX_SIGNUPS_PER_DAY} new accounts for today are taken. "
            "Please try again tomorrow.",
        )
    user = repo.add(creds.email, hash_password(creds.password))
    try:
        session.commit()
    except IntegrityError:  # the unique email; checked by the database, so no race
        raise HTTPException(status_code=409, detail="Email already registered") from None
    set_session_cookie(response, user.id)
    return UserOut.model_validate(user)


@router.post("/login")
def login(creds: Credentials, session: DbSession, response: Response) -> UserOut:
    user = UserRepository(session).get_by_email(creds.email)
    if not verify_password(creds.password, user.password_hash if user else None):
        raise HTTPException(status_code=401, detail="Wrong email or password")
    set_session_cookie(response, user.id)
    return UserOut.model_validate(user)


@router.post("/logout", status_code=204)
def logout(response: Response) -> None:
    clear_session_cookie(response)


@router.get("/me")
def me(user: CurrentUser) -> UserOut:
    return UserOut.model_validate(user)
