"""Research worker: consumes podcast.research. Run as many copies as needed."""

import asyncio
import logging

from podcast_agent.common import mq
from podcast_agent.common.db.repositories import WorkerEpisodeRepository
from podcast_agent.common.db.session import SessionLocal
from podcast_agent.research.handler import ResearchHandler
from podcast_agent.research.llm import chat_model
from podcast_agent.research.searchers.agent import AgentSearcher
from podcast_agent.research.searchers.fake import FakeSearcher
from podcast_agent.research.searchers.tavily import TavilySearcher
from podcast_agent.research.settings import settings
from podcast_agent.research.writers.fake import FakeWriter
from podcast_agent.research.writers.llm import LlmWriter

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
for noisy in ("httpx", "httpx2", "google_genai"):  # a line per HTTP request
    logging.getLogger(noisy).setLevel(logging.WARNING)
logging.getLogger("research").info(
    "fake APIs: %s, llm: %s", settings.fake_apis, settings.llm_provider
)

if settings.fake_apis:
    searcher, writer = FakeSearcher(), FakeWriter()
else:
    model = chat_model(settings)
    # The LLM picks the search queries, Tavily runs them
    searcher = AgentSearcher(model, TavilySearcher(settings.tavily_api_key))
    writer = LlmWriter(model)
handler = ResearchHandler(WorkerEpisodeRepository(SessionLocal), searcher, writer)
asyncio.run(mq.consume(settings, mq.RESEARCH, handler.handle))
