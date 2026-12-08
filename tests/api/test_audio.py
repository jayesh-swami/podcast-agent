from datetime import UTC, date, datetime

import pytest

from podcast_agent.api.dependencies import get_storage
from podcast_agent.api.main import app
from podcast_agent.common.db.models import Episode
from podcast_agent.common.enums import EpisodeStatus
from podcast_agent.common.storage import Mp3, RangeError

AUDIO = b"0123456789"


class FakeStorage:
    """Answers like MinIO, for ranges of the form bytes=2-5."""

    def get_mp3(self, key: str, byte_range: str | None = None) -> Mp3:
        if byte_range is None:
            return Mp3(AUDIO, None)
        start, end = map(int, byte_range.removeprefix("bytes=").split("-"))
        if start >= len(AUDIO):
            raise RangeError
        return Mp3(AUDIO[start : end + 1], f"bytes {start}-{end}/{len(AUDIO)}")


@pytest.fixture
def audio(new_user, db):
    """A signed-in user and the URL of their episode's audio."""
    app.dependency_overrides[get_storage] = FakeStorage  # `db` clears the overrides
    client = new_user("owner@example.com")
    briefing = client.post("/briefings", json={"topic": "Space news", "daily_time": "08:00"})
    episode = Episode(
        briefing_id=briefing.json()["id"],
        episode_date=date(2026, 12, 1),
        deliver_at=datetime.now(UTC),
        status=EpisodeStatus.READY,
        audio_key="episodes/1.mp3",
    )
    db.add(episode)
    db.commit()
    return client, f"/episodes/{episode.id}/audio"


def test_whole_file(audio):
    client, url = audio
    response = client.get(url)
    assert response.status_code == 200
    assert response.content == AUDIO
    assert response.headers["accept-ranges"] == "bytes"


def test_part_of_the_file(audio):
    client, url = audio
    response = client.get(url, headers={"Range": "bytes=2-5"})
    assert response.status_code == 206
    assert response.content == b"2345"
    assert response.headers["content-range"] == "bytes 2-5/10"


def test_past_the_end_is_416(audio):
    client, url = audio
    assert client.get(url, headers={"Range": "bytes=50-60"}).status_code == 416


def test_other_users_audio_is_hidden(audio, new_user):
    _, url = audio
    assert new_user("other@example.com").get(url).status_code == 404
