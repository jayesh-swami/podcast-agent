"""TTS worker: consumes podcast.tts. Run ONE copy: Gnani allows one request at a time."""

import logging

from podcast_agent.common import mq
from podcast_agent.tts.handler import handle, storage
from podcast_agent.tts.settings import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
logging.getLogger("pika").setLevel(logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)

storage.ensure_bucket()
channel = mq.connect(settings)
logging.getLogger("tts").info("providers: %s", settings.providers)
mq.consume(channel, mq.TTS, handle)
