"""The three worker handlers against the test database, with the fakes (no delay) and
small stand-ins in place of the paid APIs."""

from datetime import UTC, date, datetime, time

import pytest

from podcast_agent.common import mq
from podcast_agent.common.db.models import Briefing, Episode, User
from podcast_agent.common.db.repositories import WorkerEpisodeRepository
from podcast_agent.common.enums import EpisodeStatus
from podcast_agent.mailer.handler import MailerHandler
from podcast_agent.mailer.sender import Email, EmailSender
from podcast_agent.research.handler import ResearchHandler
from podcast_agent.research.searcher import no_report
from podcast_agent.research.searchers.fake import FakeSearcher
from podcast_agent.research.writers.fake import SCRIPT, FakeWriter
from podcast_agent.tts.handler import TtsHandler
from podcast_agent.tts.synthesizers.fake import SILENCE, FakeSynthesizer


class CountingSearcher(FakeSearcher):
    def __init__(self) -> None:
        super().__init__(seconds=0)
        self.calls = 0

    def search(self, topic, category, report=no_report):
        self.calls += 1
        return super().search(topic, category, report)


class FailingWriter(FakeWriter):
    def write(self, topic, sources):
        raise RuntimeError("the LLM is down")


class MemoryStorage:
    def __init__(self) -> None:
        self.objects: dict[str, bytes] = {}

    def put_mp3(self, key: str, data: bytes) -> None:
        self.objects[key] = data


class OutboxSender(EmailSender):
    def __init__(self) -> None:
        self.sent: list[Email] = []

    def send(self, email):
        self.sent.append(email)


def make_episode(sessions, **values) -> int:
    """A user with one briefing and one episode for today; values override the episode's."""
    with sessions() as session:
        user = User(email="a@example.com", password_hash="x")
        session.add(user)
        session.flush()  # assigns user.id
        briefing = Briefing(
            user_id=user.id,
            topic="AI in India",
            daily_time=time(8),
            timezone="Asia/Kolkata",
            next_run_at=datetime.now(UTC),
        )
        session.add(briefing)
        session.flush()
        episode = Episode(
            briefing_id=briefing.id,
            episode_date=date(2026, 12, 4),
            deliver_at=datetime.now(UTC),
            **values,
        )
        session.add(episode)
        session.commit()
        return episode.id


def load(sessions, episode_id: int) -> Episode:
    with sessions() as session:
        return session.get(Episode, episode_id)


# --- research


def test_research_saves_the_script_and_passes_it_on(sessions):
    episode_id = make_episode(sessions)
    handler = ResearchHandler(
        WorkerEpisodeRepository(sessions), FakeSearcher(seconds=0), FakeWriter(seconds=0)
    )
    assert handler.handle(episode_id) == mq.TTS
    episode = load(sessions, episode_id)
    assert episode.script == SCRIPT
    assert episode.sources[0] == {
        "title": "Fake source 1 on AI in India",
        "url": "https://example.com/1",
        "published": None,
    }


def test_research_redelivery_is_not_paid_twice(sessions):
    episode_id = make_episode(sessions)
    searcher = CountingSearcher()
    handler = ResearchHandler(WorkerEpisodeRepository(sessions), searcher, FakeWriter(seconds=0))
    handler.handle(episode_id)
    assert handler.handle(episode_id) == mq.TTS  # still passed on, in case the publish was lost
    assert searcher.calls == 1


def test_research_failure_is_saved_and_raised(sessions):
    episode_id = make_episode(sessions)
    handler = ResearchHandler(
        WorkerEpisodeRepository(sessions), FakeSearcher(seconds=0), FailingWriter()
    )
    with pytest.raises(RuntimeError):
        handler.handle(episode_id)
    episode = load(sessions, episode_id)
    assert episode.error == "Research: the LLM is down"
    assert episode.script is None


def test_research_skips_a_failed_episode(sessions):
    episode_id = make_episode(sessions, status=EpisodeStatus.FAILED)
    searcher = CountingSearcher()
    handler = ResearchHandler(WorkerEpisodeRepository(sessions), searcher, FakeWriter(seconds=0))
    assert handler.handle(episode_id) is None
    assert searcher.calls == 0


def test_steps_are_saved_for_the_waiting_user(sessions):
    episode_id = make_episode(sessions)
    episodes = WorkerEpisodeRepository(sessions)
    ResearchHandler(episodes, FakeSearcher(seconds=0), FakeWriter(seconds=0)).handle(episode_id)
    TtsHandler(episodes, FakeSynthesizer(0), MemoryStorage()).handle(episode_id)
    assert load(sessions, episode_id).steps == [
        "Deciding what to search for",
        "Searched for “AI in India” and found 3 articles",
        "Writing a script from 3 articles",
        "Recording part 1 of 3",
        "Recording part 2 of 3",
        "Recording part 3 of 3",
    ]


# --- tts


def test_tts_stores_the_mp3_and_marks_ready(sessions):
    episode_id = make_episode(sessions, script=SCRIPT)
    storage = MemoryStorage()
    TtsHandler(WorkerEpisodeRepository(sessions), FakeSynthesizer(0), storage).handle(episode_id)
    episode = load(sessions, episode_id)
    assert episode.status == EpisodeStatus.READY
    assert episode.audio_key == f"episodes/{episode_id}.mp3"
    assert storage.objects[episode.audio_key] == SILENCE * 3  # 4,456 characters: 3 chunks


def test_tts_waits_for_the_script(sessions):
    episode_id = make_episode(sessions)
    storage = MemoryStorage()
    TtsHandler(WorkerEpisodeRepository(sessions), FakeSynthesizer(0), storage).handle(episode_id)
    assert storage.objects == {}
    assert load(sessions, episode_id).status == EpisodeStatus.PENDING


# --- mailer


def test_mailer_sends_once(sessions):
    episode_id = make_episode(sessions, script=SCRIPT, status=EpisodeStatus.READY)
    sender = OutboxSender()
    handler = MailerHandler(WorkerEpisodeRepository(sessions), sender, "https://app.example")
    handler.handle(episode_id)
    handler.handle(episode_id)  # a redelivery
    (email,) = sender.sent
    assert (email.to, email.subject) == ("a@example.com", "New episode: AI in India")
    assert f"https://app.example/episodes/{episode_id}" in email.text
    assert load(sessions, episode_id).emailed_at is not None


def test_mailer_skips_an_episode_that_is_not_ready(sessions):
    episode_id = make_episode(sessions)
    sender = OutboxSender()
    MailerHandler(WorkerEpisodeRepository(sessions), sender, "https://app.example").handle(
        episode_id
    )
    assert sender.sent == []
