"""Load test: N briefings due at the same moment, then time every episode.

Start the stack with fake APIs first, e.g. `make up FAKE_APIS=true RESEARCH=2`, then
    uv run python scripts/load.py --briefings 50

It inserts N test users with one briefing each, due now (straight into Postgres: this
tests the pipeline, not sign-up). The scheduler picks them up on its next tick. It then
samples the queue depths until every episode is emailed or failed, and prints the times.
All times come from Postgres (created_at, ready_at, emailed_at). Test users from earlier
runs are deleted first.
"""

import argparse
import statistics
import time
from datetime import UTC, datetime, timedelta

import httpx
from sqlalchemy import delete, select

from podcast_agent.common import mq
from podcast_agent.common.db.models import Briefing, Episode, User
from podcast_agent.common.db.session import SessionLocal
from podcast_agent.common.enums import EpisodeStatus
from podcast_agent.common.settings import CommonSettings

EMAIL_DOMAIN = "load.test"  # reserved TLD: nothing is ever sent there for real
QUEUES = (mq.RESEARCH, mq.TTS, mq.EMAIL)

settings = CommonSettings()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--briefings", type=int, default=50)
    parser.add_argument("--timeout-minutes", type=float, default=60)
    args = parser.parse_args()

    start = datetime.now(UTC)
    create_briefings(args.briefings, due=start)
    print(f"{args.briefings} briefings due at {start:%H:%M:%S} UTC; waiting for the scheduler...")

    peaks = dict.fromkeys(QUEUES, 0)
    deadline = time.monotonic() + args.timeout_minutes * 60
    while time.monotonic() < deadline:
        depths = queue_depths()
        peaks = {q: max(peaks[q], depths[q]) for q in QUEUES}
        done, total = progress()
        print(
            f"  {done}/{total} done | queued: "
            + ", ".join(f"{q.split('.')[1]} {depths[q]}" for q in QUEUES)
        )
        if total == args.briefings and done == total:
            break
        time.sleep(5)
    report(args.briefings, peaks)


def create_briefings(n: int, due: datetime) -> None:
    with SessionLocal() as session:
        session.execute(delete(User).where(User.email.like(f"%@{EMAIL_DOMAIN}")))  # cascades
        users = [User(email=f"user{i}@{EMAIL_DOMAIN}", password_hash="-") for i in range(n)]
        session.add_all(users)
        session.flush()
        session.add_all(
            Briefing(
                user_id=u.id,
                topic=f"Load test topic {i}",
                daily_time=due.time().replace(microsecond=0),
                timezone="UTC",
                next_run_at=due,
            )
            for i, u in enumerate(users)
        )
        session.commit()


def load_test_episodes(session):
    return session.scalars(
        select(Episode).join(Briefing).join(User).where(User.email.like(f"%@{EMAIL_DOMAIN}"))
    ).all()


def progress() -> tuple[int, int]:
    with SessionLocal() as session:
        episodes = load_test_episodes(session)
    done = sum(1 for e in episodes if e.emailed_at or e.status == EpisodeStatus.FAILED)
    return done, len(episodes)


def queue_depths() -> dict[str, int]:
    """From RabbitMQ's management API, which costs the broker nothing measurable."""
    response = httpx.get(
        f"http://{settings.rabbitmq_host}:15672/api/queues/%2F",
        auth=(settings.rabbitmq_user, settings.rabbitmq_password),
        timeout=5,
    )
    by_name = {q["name"]: q.get("messages", 0) for q in response.json()}
    return {q: by_name.get(q, 0) for q in QUEUES}


def report(n: int, peaks: dict[str, int]) -> None:
    with SessionLocal() as session:
        episodes = load_test_episodes(session)
    ready = [e for e in episodes if e.ready_at]
    emailed = [e for e in episodes if e.emailed_at]
    failed = [e for e in episodes if e.status == EpisodeStatus.FAILED]
    first_created = min(e.created_at for e in episodes)

    def seconds(deltas: list[timedelta]) -> str:
        s = sorted(d.total_seconds() for d in deltas)
        if not s:
            return "-"
        p95 = s[min(len(s) - 1, round(0.95 * (len(s) - 1)))]
        return f"median {statistics.median(s):.1f} s, p95 {p95:.1f} s, max {s[-1]:.1f} s"

    print(
        f"\nbriefings {n}, episodes {len(episodes)}, ready {len(ready)}, "
        f"emailed {len(emailed)}, failed {len(failed)}"
    )
    if ready:
        last_ready = max(e.ready_at for e in ready)
        span = (last_ready - first_created).total_seconds()
        print(f"all ready after {span:.0f} s: {len(ready) / span * 60:.1f} episodes/min")
        print(f"queued -> ready:   {seconds([e.ready_at - e.created_at for e in ready])}")
    if emailed:
        print(f"ready -> emailed:  {seconds([e.emailed_at - e.ready_at for e in emailed])}")
    print("peak queue depth:  " + ", ".join(f"{q.split('.')[1]} {peaks[q]}" for q in QUEUES))


if __name__ == "__main__":
    main()
