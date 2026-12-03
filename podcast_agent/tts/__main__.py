"""TTS worker: consumes podcast.tts. Run ONE copy with concurrency 1: Gnani allows
one request at a time."""

import asyncio
import logging

from podcast_agent.common import mq
from podcast_agent.tts.handler import handle, storage
from podcast_agent.tts.settings import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("tts").info("providers: %s", settings.providers)
storage.ensure_bucket()
asyncio.run(mq.consume(settings, mq.TTS, handle))
