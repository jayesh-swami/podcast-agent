"""Mailer: consumes podcast.email. Run as many copies as needed."""

import logging

from podcast_agent.common import mq
from podcast_agent.mailer.handler import handle
from podcast_agent.mailer.settings import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
logging.getLogger("pika").setLevel(logging.WARNING)

channel = mq.connect(settings)
logging.getLogger("mailer").info("providers: %s", settings.providers)
mq.consume(channel, mq.EMAIL, handle)
