"""A research agent: Evon picks its own search queries with a search tool, looks at the
results and decides whether to search again, at most MAX_SEARCHES times. Another
Searcher (Tavily) runs each search. If Evon calls no tool, the topic itself is searched,
as without the agent."""

import json
import logging
from datetime import date

from podcast_agent.research import evon
from podcast_agent.research.searcher import Searcher, Source

logger = logging.getLogger("research")

MAX_SEARCHES = 3  # bounds the cost: Tavily credits and Evon tokens per episode
SOURCES_PER_SEARCH = 4  # the best few of each search, so the writer's prompt stays small
SNIPPET_CHARS = 200  # Evon sees titles and a snippet; the writer gets the full text

# {today} is filled in per call: without the date, Evon once searched for "... 2023".
SYSTEM_PROMPT = (
    "Today is {today}. You research today's news for a daily audio briefing. "
    "Always respond in English. "
    "Use the search tool to find news from the last 24 hours on the user's topic. Start "
    "with a focused query. Look at the results: if they are thin or off-topic, search "
    f"again with a different query. You can search at most {MAX_SEARCHES} times. When "
    "you have enough relevant stories, stop searching and answer with the word DONE."
)

SEARCH_TOOL = {
    "type": "function",
    "function": {
        "name": "search",
        "description": "Search news and articles published in the last 24 hours.",
        "parameters": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "A search query"}},
            "required": ["query"],
        },
    },
}


class AgentSearcher(Searcher):
    def __init__(self, api_key: str, searcher: Searcher) -> None:
        self._api_key = api_key
        self._searcher = searcher

    def search(self, topic: str, category: str) -> list[Source]:
        """Ask Evon -> run the searches it calls -> show it the results -> repeat until
        it stops or MAX_SEARCHES is reached."""
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT.format(today=date.today().isoformat())},
            {"role": "user", "content": f"<topic>{topic}</topic>"},
        ]
        found: dict[str, Source] = {}  # by url: an article two searches found counts once
        searches = 0
        while searches < MAX_SEARCHES:
            calls = self._ask(messages).get("tool_calls") or []
            if not calls:
                break  # Evon has enough
            calls = calls[: MAX_SEARCHES - searches]
            messages.append({"role": "assistant", "content": "", "tool_calls": calls})
            for call in calls:
                query = _query(call, default=topic)
                sources = self._searcher.search(query, category)[:SOURCES_PER_SEARCH]
                searches += 1
                logger.info("agent search %d: %r, %d sources", searches, query, len(sources))
                for s in sources:
                    found.setdefault(s.url, s)
                messages.append(
                    {"role": "tool", "tool_call_id": call["id"], "content": _summary(sources)}
                )
        if searches == 0:  # Evon called no tool: search the topic as it is
            return self._searcher.search(topic, category)
        return list(found.values())

    def _ask(self, messages: list[dict]) -> dict:
        """One Evon turn with the search tool: its message, with any tool calls."""
        payload = {
            "messages": messages,
            "tools": [SEARCH_TOOL],
            "max_tokens": 300,  # a tool call or "DONE"
            "reasoning_effort": "none",  # see writers/evon.py
        }
        return evon.chat(self._api_key, payload, timeout=60)["message"]


def _query(call: dict, default: str) -> str:
    """The query Evon asked for; the topic if its arguments aren't valid JSON."""
    try:
        return json.loads(call["function"]["arguments"])["query"] or default
    except ValueError, KeyError, TypeError:
        return default


def _summary(sources: list[Source]) -> str:
    """What Evon sees of a search: titles and snippets, enough to judge relevance."""
    if not sources:
        return "No results."
    return "\n".join(f"- {s.title}: {s.content[:SNIPPET_CHARS]}" for s in sources)
