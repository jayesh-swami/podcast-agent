"""Research worker: consumes podcast.research. Run as many copies as needed."""

import logging

from podcast_agent.common import mq
from podcast_agent.research.handler import handle
from podcast_agent.research.settings import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
logging.getLogger("pika").setLevel(logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)

channel = mq.connect(settings)
logging.getLogger("research").info("providers: %s", settings.providers)
mq.consume(channel, mq.RESEARCH, lambda episode_id: handle(channel, episode_id))
