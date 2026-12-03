"""Research worker: consumes podcast.research. Run as many copies as needed."""

import asyncio
import logging

from podcast_agent.common import mq
from podcast_agent.research.handler import handle
from podcast_agent.research.settings import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("research").info("providers: %s", settings.providers)
asyncio.run(mq.consume(settings, mq.RESEARCH, handle))
