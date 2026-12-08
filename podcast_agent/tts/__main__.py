"""TTS worker: consumes podcast.tts. Run ONE copy: each episode in progress holds a
WebSocket to Gnani, which allows 20 at once per account."""

import asyncio
import logging

from podcast_agent.common import mq
from podcast_agent.common.db.repositories import WorkerEpisodeRepository
from podcast_agent.common.db.session import SessionLocal
from podcast_agent.common.storage import AudioStorage
from podcast_agent.tts.handler import TtsHandler
from podcast_agent.tts.settings import settings
from podcast_agent.tts.synthesizers.fake import FakeSynthesizer
from podcast_agent.tts.synthesizers.gnani import GnaniSynthesizer

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
logging.getLogger("websockets").setLevel(logging.WARNING)
logging.getLogger("tts").info("fake APIs: %s", settings.fake_apis)

if settings.fake_apis:
    synthesizer = FakeSynthesizer()
else:
    synthesizer = GnaniSynthesizer(settings.gnani_api_key, settings.tts_voice)
storage = AudioStorage(settings)
storage.ensure_bucket()
handler = TtsHandler(WorkerEpisodeRepository(SessionLocal), synthesizer, storage)
asyncio.run(mq.consume(settings, mq.TTS, handler.handle))
