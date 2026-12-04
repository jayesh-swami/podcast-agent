"""TTS worker: consumes podcast.tts. Run ONE copy with concurrency 1: Gnani allows
one request at a time."""

import asyncio
import logging

from podcast_agent.api.db.repositories import WorkerEpisodeRepository
from podcast_agent.api.db.session import SessionLocal
from podcast_agent.common import mq
from podcast_agent.common.storage import AudioStorage
from podcast_agent.tts.handler import TtsHandler
from podcast_agent.tts.settings import settings
from podcast_agent.tts.synthesizers.fake import FakeSynthesizer
from podcast_agent.tts.synthesizers.gnani import GnaniSynthesizer

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("tts").info("providers: %s", settings.providers)

if settings.providers == "fake":
    synthesizer = FakeSynthesizer()
else:
    synthesizer = GnaniSynthesizer(settings.gnani_api_key, settings.tts_voice)
storage = AudioStorage(settings)
storage.ensure_bucket()
handler = TtsHandler(WorkerEpisodeRepository(SessionLocal), synthesizer, storage)
asyncio.run(mq.consume(settings, mq.TTS, handler.handle))
