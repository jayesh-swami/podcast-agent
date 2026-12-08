"""Research worker: consumes podcast.research. Run as many copies as needed."""

import asyncio
import logging

from podcast_agent.api.db.repositories import WorkerEpisodeRepository
from podcast_agent.api.db.session import SessionLocal
from podcast_agent.common import mq
from podcast_agent.research import llm, llm_client
from podcast_agent.research.handler import ResearchHandler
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
    if settings.llm_provider == "gemini":
        model = llm.gemini(settings.gemini_api_key, settings.gemini_model)
        client = llm_client.gemini(settings.gemini_api_key, settings.gemini_model)
    else:
        model = llm.evon(settings.gnani_api_key)
        client = llm_client.evon(settings.gnani_api_key)
    # The LLM picks the search queries, Tavily runs them
    searcher = AgentSearcher(client, TavilySearcher(settings.tavily_api_key))
    writer = LlmWriter(model)
handler = ResearchHandler(WorkerEpisodeRepository(SessionLocal), searcher, writer)
asyncio.run(mq.consume(settings, mq.RESEARCH, handler.handle))
