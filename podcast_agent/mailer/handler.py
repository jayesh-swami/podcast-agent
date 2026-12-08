"""Stage 3 of 3, the email. Takes an episode id from podcast.email (queued by the
scheduler at the delivery time) and emails the owner a link to the episode, once."""

import logging

from podcast_agent.common.db.repositories import WorkerEpisodeRepository
from podcast_agent.mailer.episode_email import episode_email
from podcast_agent.mailer.sender import EmailSender

logger = logging.getLogger("mailer")


class MailerHandler:
    def __init__(
        self, episodes: WorkerEpisodeRepository, sender: EmailSender, app_url: str
    ) -> None:
        self._episodes = episodes
        self._sender = sender
        self._app_url = app_url

    def handle(self, episode_id: int) -> None:
        """Load -> skip if sent -> send the link -> mark it emailed."""
        task = self._episodes.email_task(episode_id)
        if task is None:
            return  # deleted, not ready, or a redelivery of one already sent
        episode_url = f"{self._app_url}/episodes/{episode_id}"
        self._sender.send(episode_email(task, episode_url, self._app_url))
        # If the worker dies before this, the email goes out twice on the retry: at
        # least once, like every stage here.
        self._episodes.mark_emailed(episode_id)
        logger.info("episode %d: emailed", episode_id)
