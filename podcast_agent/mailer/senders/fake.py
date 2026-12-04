"""A stand-in for Gmail: logs the email instead of sending it, after a delay."""

import logging
import time

from podcast_agent.mailer.sender import EmailSender

logger = logging.getLogger("mailer")


class FakeSender(EmailSender):
    # As long as one real send took (Gmail login included), measured once
    def __init__(self, seconds: float = 0.8) -> None:
        self._seconds = seconds

    def send(self, to: str, subject: str, body: str) -> None:
        time.sleep(self._seconds)
        logger.info("fake send to %s: %s", to, subject)
