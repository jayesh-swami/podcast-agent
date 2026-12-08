from datetime import date, datetime, time
from typing import Annotated
from zoneinfo import available_timezones

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, StringConstraints

from podcast_agent.api.constants import MIN_PASSWORD_LENGTH
from podcast_agent.common.db.models.briefing import MAX_TOPIC_LENGTH
from podcast_agent.common.enums import Category, EpisodeStatus

TIMEZONES = available_timezones()


def _known_timezone(name: str) -> str:
    if name not in TIMEZONES:
        raise ValueError("unknown timezone, use an IANA name like Asia/Kolkata")
    return name


# 128 max: argon2 hashes any length, but there's no reason to accept megabytes.
Password = Annotated[str, Field(min_length=MIN_PASSWORD_LENGTH, max_length=128)]
Topic = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=3, max_length=MAX_TOPIC_LENGTH)
]
Timezone = Annotated[str, AfterValidator(_known_timezone)]


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: Password


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str


class BriefingCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    topic: Topic
    category: Category = Category.GENERAL
    daily_time: time = Field(description="Local time of day, e.g. 08:00")
    timezone: Timezone = "UTC"


class BriefingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    topic: str
    category: Category
    daily_time: time
    timezone: str
    next_run_at: datetime
    created_at: datetime


class EpisodeSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    briefing_id: int
    episode_date: date
    status: EpisodeStatus
    created_at: datetime


class EpisodeDetail(EpisodeSummary):
    steps: list[str]
    script: str | None
    sources: list[dict] | None
    error: str | None
