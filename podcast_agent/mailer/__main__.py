"""Mailer: consumes podcast.email. Run as many copies as needed."""

import asyncio
import logging

from podcast_agent.common import mq
from podcast_agent.common.db.repositories import WorkerEpisodeRepository
from podcast_agent.common.db.session import SessionLocal
from podcast_agent.mailer.handler import MailerHandler
from podcast_agent.mailer.senders.fake import FakeSender
from podcast_agent.mailer.senders.smtp import SmtpSender
from podcast_agent.mailer.settings import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
logging.getLogger("mailer").info("fake APIs: %s", settings.fake_apis)

if settings.fake_apis:
    sender = FakeSender()
else:
    sender = SmtpSender(settings.smtp_user, settings.smtp_password, settings.email_from_name)
handler = MailerHandler(WorkerEpisodeRepository(SessionLocal), sender, settings.app_url)
asyncio.run(mq.consume(settings, mq.EMAIL, handler.handle))
