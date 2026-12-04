"""Research worker: consumes podcast.research. Run as many copies as needed."""

import asyncio
import logging

from podcast_agent.api.db.repositories import WorkerEpisodeRepository
from podcast_agent.api.db.session import SessionLocal
from podcast_agent.common import mq
from podcast_agent.research.handler import ResearchHandler
from podcast_agent.research.searchers.agent import AgentSearcher
from podcast_agent.research.searchers.fake import FakeSearcher
from podcast_agent.research.searchers.tavily import TavilySearcher
from podcast_agent.research.settings import settings
from podcast_agent.research.writers.evon import EvonWriter
from podcast_agent.research.writers.fake import FakeWriter

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("research").info("providers: %s", settings.providers)

if settings.providers == "fake":
    searcher, writer = FakeSearcher(), FakeWriter()
else:
    # Evon picks the search queries, Tavily runs them
    searcher = AgentSearcher(settings.gnani_api_key, TavilySearcher(settings.tavily_api_key))
    writer = EvonWriter(settings.gnani_api_key)
handler = ResearchHandler(WorkerEpisodeRepository(SessionLocal), searcher, writer)
asyncio.run(mq.consume(settings, mq.RESEARCH, handler.handle))
