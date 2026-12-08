from datetime import date

from podcast_agent.common.db.repositories.worker_episode import EmailTask
from podcast_agent.mailer.episode_email import episode_email


def make(topic: str = "AI in India", script: str = "Good morning.\n\nStory one."):
    task = EmailTask("a@example.com", topic, date(2026, 12, 8), script)
    return episode_email(task, "https://app.example/episodes/7", "https://app.example")


def test_both_versions_have_the_start_and_the_link():
    email = make()
    for body in (email.text, email.html):
        assert "Tuesday, 8 December" in body
        assert "Good morning." in body
        assert "Story one." not in body  # only the start
        assert "https://app.example/episodes/7" in body


def test_topic_cannot_add_html():
    email = make(topic="<script>alert(1)</script>")
    assert "<script>" not in email.html
    assert "&lt;script&gt;" in email.html


def test_line_break_in_the_topic_does_not_reach_the_subject():
    assert make(topic="AI\nBcc: someone@example.com").subject == (
        "New episode: AI Bcc: someone@example.com"
    )
