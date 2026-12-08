"""A research agent: the LLM picks its own search queries, looks at the results and decides
whether to search again. LangChain runs that loop, and another Searcher (Tavily) each search."""

import logging
from datetime import date

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, ToolCallLimitMiddleware
from langchain.messages import ToolMessage
from langchain.tools import BaseTool, tool
from langchain_core.language_models import BaseChatModel

from podcast_agent.research.searcher import Searcher, Source

logger = logging.getLogger("research")

MAX_SEARCHES = 3  # bounds the cost: Tavily credits and LLM tokens per episode
SOURCES_PER_SEARCH = 4  # the best few of each search, so the writer's prompt stays small
SNIPPET_CHARS = 200  # the LLM sees titles and a snippet; the writer gets the full text

# {today} is filled in per call: without the date, Evon once searched for "... 2023".
SYSTEM_PROMPT = (
    "Today is {today}. You research today's news for a daily audio briefing. "
    "Always respond in English. "
    "Use the search tool to find news from the last 24 hours on the user's topic. Start "
    "with a focused query. Look at the results: if they are thin or off-topic, search "
    f"again with a different query. You can search at most {MAX_SEARCHES} times. When "
    "you have enough relevant stories, stop searching and answer with the word DONE."
)


class AgentSearcher(Searcher):
    def __init__(self, model: BaseChatModel, searcher: Searcher) -> None:
        self._model = model
        self._searcher = searcher

    def search(self, topic: str, category: str) -> list[Source]:
        """Let the agent search until it stops -> collect what its searches found, each
        article once. If that's nothing, search the topic as it is."""
        agent = create_agent(
            self._model,
            tools=[self._search_tool(category)],
            system_prompt=SYSTEM_PROMPT.format(today=date.today().isoformat()),
            middleware=[
                # Both: the LLM can ask for several searches in one reply
                ToolCallLimitMiddleware(run_limit=MAX_SEARCHES),
                ModelCallLimitMiddleware(run_limit=MAX_SEARCHES),
            ],
        )
        result = agent.invoke({"messages": [("user", f"<topic>{topic}</topic>")]})
        found: dict[str, Source] = {}
        for message in result["messages"]:
            if isinstance(message, ToolMessage):
                for source in message.artifact or []:
                    found.setdefault(source.url, source)
        return list(found.values()) or self._searcher.search(topic, category)

    def _search_tool(self, category: str) -> BaseTool:
        """The tool the LLM may ask for. It only chooses the query; the category is ours."""

        # Returns two things: the text for the LLM, and the sources themselves (the
        # "artifact"), which stay with the message for us
        @tool(response_format="content_and_artifact")
        def search(query: str) -> tuple[str, list[Source]]:
            """Search news and articles published in the last 24 hours."""
            sources = self._searcher.search(query, category)[:SOURCES_PER_SEARCH]
            logger.info("agent search: %r, %d sources", query, len(sources))
            return _summary(sources), sources

        return search


def _summary(sources: list[Source]) -> str:
    """What the LLM sees of a search: titles and snippets, enough to judge relevance."""
    if not sources:
        return "No results."
    return "\n".join(f"- {s.title}: {s.content[:SNIPPET_CHARS]}" for s in sources)
