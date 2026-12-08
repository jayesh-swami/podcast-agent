from datetime import UTC, date, datetime

from podcast_agent.api.constants import MAX_BRIEFINGS_PER_USER
from podcast_agent.common.db.models import Episode
from podcast_agent.common.enums import EpisodeStatus

BRIEFING = {
    "topic": "Startup funding in Bengaluru",
    "daily_time": "08:00",
    "timezone": "Asia/Kolkata",
}


def test_create_and_list(new_user):
    client = new_user("a@example.com")
    created = client.post("/briefings", json=BRIEFING)
    assert created.status_code == 201
    assert created.json()["category"] == "general"  # the default
    assert [b["topic"] for b in client.get("/briefings").json()] == [BRIEFING["topic"]]


def test_category_is_kept(new_user):
    client = new_user("a@example.com")
    assert (
        client.post("/briefings", json={**BRIEFING, "category": "finance"}).json()["category"]
        == "finance"
    )


def test_unknown_category_is_422(new_user):
    client = new_user("a@example.com")
    assert client.post("/briefings", json={**BRIEFING, "category": "sports"}).status_code == 422


def test_old_timezone_name_is_accepted(new_user):
    # Chrome reports India as Asia/Calcutta, the old name of Asia/Kolkata
    client = new_user("a@example.com")
    created = client.post("/briefings", json={**BRIEFING, "timezone": "Asia/Calcutta"})
    assert created.status_code == 201


def test_no_timezone_means_utc(new_user):
    client = new_user("a@example.com")
    body = {key: value for key, value in BRIEFING.items() if key != "timezone"}
    created = client.post("/briefings", json=body)
    assert created.status_code == 201
    assert created.json()["timezone"] == "UTC"


def test_unknown_timezone_is_422(new_user):
    client = new_user("a@example.com")
    assert client.post("/briefings", json={**BRIEFING, "timezone": "Mars/Base"}).status_code == 422


def test_briefings_capped_per_user(new_user):
    client = new_user("a@example.com")
    for _ in range(MAX_BRIEFINGS_PER_USER):
        assert client.post("/briefings", json=BRIEFING).status_code == 201
    assert client.post("/briefings", json=BRIEFING).status_code == 409


def test_episodes_newest_first(new_user, db):
    client = new_user("a@example.com")
    briefing_id = client.post("/briefings", json=BRIEFING).json()["id"]
    for day in (1, 3, 2):
        add_episode(db, briefing_id, date(2026, 12, day))
    dates = [e["episode_date"] for e in client.get(f"/briefings/{briefing_id}/episodes").json()]
    assert dates == ["2026-12-03", "2026-12-02", "2026-12-01"]


def test_other_users_briefing_is_hidden(new_user, db):
    owner = new_user("owner@example.com")
    other = new_user("other@example.com")
    briefing_id = owner.post("/briefings", json=BRIEFING).json()["id"]
    episode_id = add_episode(db, briefing_id, date(2026, 12, 1))

    assert other.get("/briefings").json() == []
    # 404, not 403: don't reveal that the briefing exists
    assert other.get(f"/briefings/{briefing_id}").status_code == 404
    assert other.get(f"/briefings/{briefing_id}/episodes").status_code == 404
    assert other.get(f"/episodes/{episode_id}").status_code == 404
    assert other.delete(f"/briefings/{briefing_id}").status_code == 404
    assert owner.get(f"/briefings/{briefing_id}").status_code == 200  # still there


def test_delete_removes_episodes(new_user, db):
    client = new_user("a@example.com")
    briefing_id = client.post("/briefings", json=BRIEFING).json()["id"]
    episode_id = add_episode(db, briefing_id, date(2026, 12, 1))
    assert client.delete(f"/briefings/{briefing_id}").status_code == 204
    assert client.get(f"/briefings/{briefing_id}").status_code == 404
    assert client.get(f"/episodes/{episode_id}").status_code == 404


def add_episode(db, briefing_id: int, episode_date: date) -> int:
    episode = Episode(
        briefing_id=briefing_id,
        episode_date=episode_date,
        deliver_at=datetime.now(UTC),
        status=EpisodeStatus.READY,
    )
    db.add(episode)
    db.commit()
    return episode.id
