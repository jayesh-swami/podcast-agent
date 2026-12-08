"""Stage 3 of 3, the email. Takes an episode id from podcast.email (queued by the
scheduler at the delivery time) and emails the owner a link to the episode, once."""

import logging

from podcast_agent.common.db.repositories import WorkerEpisodeRepository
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
        self._sender.send(
            to=task.to,
            subject=f"Your briefing is ready: {task.topic}",
            body=(
                f'Your five-minute briefing on "{task.topic}" for {task.episode_date} is ready.\n\n'
                f"Listen here: {self._app_url}/episodes/{episode_id}\n"
            ),
        )
        # If the worker dies before this, the email goes out twice on the retry: at
        # least once, like every stage here.
        self._episodes.mark_emailed(episode_id)
        logger.info("episode %d: emailed", episode_id)
