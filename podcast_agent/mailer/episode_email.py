"""The email about a new episode: what it's about, how it starts and a button to listen."""

import textwrap
from html import escape
from pathlib import Path
from string import Template

from podcast_agent.common.db.repositories.worker_episode import EmailTask
from podcast_agent.mailer.sender import Email

HTML = Template(Path(__file__).with_name("episode_email.html").read_text())
TEASER_CHARS = 250


def episode_email(task: EmailTask, episode_url: str, app_url: str) -> Email:
    topic = " ".join(task.topic.split())  # a line break isn't allowed in a subject
    day = f"{task.episode_date:%A}, {task.episode_date.day} {task.episode_date:%B}"
    teaser = textwrap.shorten(task.script.split("\n\n")[0], TEASER_CHARS, placeholder="…")
    return Email(
        to=task.to,
        subject=f"New episode: {topic}",
        text=f"{topic}\n{day}\n\n{teaser}\n\nListen now: {episode_url}\n",
        # Escaped: the topic is the user's own text, the teaser the LLM's
        html=HTML.substitute(
            topic=escape(topic),
            day=day,
            teaser=escape(teaser),
            episode_url=escape(episode_url),
            app_url=escape(app_url),
        ),
    )
