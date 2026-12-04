"""The research agent's loop, with a scripted Evon and a recording searcher."""

import json

from podcast_agent.research.searcher import Searcher, Source
from podcast_agent.research.searchers.agent import MAX_SEARCHES, AgentSearcher


class RecordingSearcher(Searcher):
    def __init__(self) -> None:
        self.queries: list[str] = []

    def search(self, topic, category):
        self.queries.append(topic)
        # Two results per query; "shared" comes back from every query
        return [
            Source(f"{topic} story", f"https://example.com/{topic}", None, "Text."),
            Source("Shared story", "https://example.com/shared", None, "Text."),
        ]


class ScriptedAgent(AgentSearcher):
    """Evon's replies are given in advance, one per turn."""

    def __init__(self, replies: list[dict]) -> None:
        super().__init__(api_key="unused", searcher=RecordingSearcher())
        self.replies = replies
        self.turns = 0

    def _ask(self, messages):
        self.turns += 1
        return self.replies.pop(0)


def call(query: str, call_id: str = "1") -> dict:
    return {
        "tool_calls": [{"id": call_id, "function": {"arguments": json.dumps({"query": query})}}]
    }


def test_searches_what_evon_asks_until_it_stops():
    agent = ScriptedAgent(
        [call("funding Bengaluru"), call("Karnataka grants"), {"content": "DONE"}]
    )
    sources = agent.search("startup news", "news")
    assert agent._searcher.queries == ["funding Bengaluru", "Karnataka grants"]
    assert [s.url for s in sources] == [
        "https://example.com/funding Bengaluru",
        "https://example.com/shared",  # found twice, kept once
        "https://example.com/Karnataka grants",
    ]


def test_no_tool_call_searches_the_topic():
    agent = ScriptedAgent([{"content": "DONE"}])
    agent.search("startup news", "news")
    assert agent._searcher.queries == ["startup news"]


def test_stops_at_the_search_limit():
    agent = ScriptedAgent([call(f"query {i}") for i in range(MAX_SEARCHES + 2)])
    agent.search("startup news", "news")
    assert len(agent._searcher.queries) == MAX_SEARCHES
    assert agent.turns == MAX_SEARCHES  # no extra Evon call once the limit is reached


def test_bad_arguments_fall_back_to_the_topic():
    bad = {"tool_calls": [{"id": "1", "function": {"arguments": "not json"}}]}
    agent = ScriptedAgent([bad, {"content": "DONE"}])
    agent.search("startup news", "news")
    assert agent._searcher.queries == ["startup news"]
