from datetime import UTC, datetime, timedelta

import jwt
from fastapi import Response
from pwdlib import PasswordHash

from podcast_agent.api.constants import SESSION_COOKIE
from podcast_agent.api.settings import settings

password_hash = PasswordHash.recommended()  # argon2
# Checked when the email is unknown, so a login takes as long either way and
# its timing doesn't reveal which emails have accounts.
DUMMY_HASH = password_hash.hash("not-a-real-password")


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed: str | None) -> bool:
    return password_hash.verify(password, hashed or DUMMY_HASH) and hashed is not None


def set_session_cookie(response: Response, user_id: int) -> None:
    """A signed JWT with the user's id, in a cookie JavaScript can't read."""
    expires = timedelta(days=settings.jwt_expiry_days)
    token = jwt.encode(
        {"sub": str(user_id), "exp": datetime.now(UTC) + expires},
        settings.jwt_secret,
        algorithm="HS256",
    )
    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=int(expires.total_seconds()),
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(SESSION_COOKIE, httponly=True, secure=settings.cookie_secure)


def user_id_from_token(token: str) -> int | None:
    """The user id in a valid, unexpired token, else None."""
    try:
        claims = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
        return int(claims["sub"])
    except jwt.InvalidTokenError, KeyError, ValueError:
        return None
