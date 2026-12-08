"""The research agent's loop, with a scripted LLM and a recording searcher."""

from collections.abc import Iterator

import pytest
from langchain_core.messages import AIMessage

from podcast_agent.research.searcher import Searcher, Source, no_report
from podcast_agent.research.searchers.agent import MAX_SEARCHES, AgentSearcher
from tests.unit.scripted_model import ScriptedModel

DONE = AIMessage("DONE")


class RecordingSearcher(Searcher):
    def __init__(self) -> None:
        self.queries: list[str] = []

    def search(self, topic, category, report=no_report):
        self.queries.append(topic)
        # Two results per query; "shared" comes back from every query
        return [
            Source(f"{topic} story", f"https://example.com/{topic}", None, "Text."),
            Source("Shared story", "https://example.com/shared", None, "Text."),
        ]


def ask_for(*queries: str) -> AIMessage:
    """A reply that asks for these searches."""
    return AIMessage(
        "", tool_calls=[{"name": "search", "args": {"query": q}, "id": q} for q in queries]
    )


@pytest.fixture
def searcher():
    return RecordingSearcher()


def run(searcher: Searcher, replies: list[AIMessage] | Iterator[AIMessage]) -> list[Source]:
    return AgentSearcher(ScriptedModel(messages=iter(replies)), searcher).search(
        "startup news", "news"
    )


def test_searches_what_the_llm_asks_until_it_stops(searcher):
    sources = run(searcher, [ask_for("funding Bengaluru"), ask_for("Karnataka grants"), DONE])
    assert searcher.queries == ["funding Bengaluru", "Karnataka grants"]
    assert [s.url for s in sources] == [
        "https://example.com/funding Bengaluru",
        "https://example.com/shared",  # found twice, kept once
        "https://example.com/Karnataka grants",
    ]


def test_searches_are_reported(searcher):
    steps = []
    model = ScriptedModel(messages=iter([ask_for("funding Bengaluru"), DONE]))
    AgentSearcher(model, searcher).search("startup news", "news", steps.append)
    assert steps == ["Searched for “funding Bengaluru” and found 2 articles"]


def test_no_tool_call_searches_the_topic(searcher):
    run(searcher, [DONE])
    assert searcher.queries == ["startup news"]


def test_stops_at_the_search_limit(searcher):
    replies = (ask_for(f"query {i}") for i in range(MAX_SEARCHES + 2))
    run(searcher, replies)
    assert len(searcher.queries) == MAX_SEARCHES
    # No extra LLM call once the limit is reached: the next reply was never asked for
    assert next(replies).tool_calls[0]["args"] == {"query": f"query {MAX_SEARCHES}"}


def test_many_searches_in_one_reply_are_limited_too(searcher):
    run(searcher, [ask_for(*(f"query {i}" for i in range(MAX_SEARCHES + 2))), DONE])
    assert len(searcher.queries) == MAX_SEARCHES


def test_bad_arguments_fall_back_to_the_topic(searcher):
    bad = AIMessage("", tool_calls=[{"name": "search", "args": {}, "id": "1"}])
    run(searcher, [bad, DONE])
    assert searcher.queries == ["startup news"]


def test_failed_search_fails_the_episode():
    class BrokenSearcher(Searcher):
        def search(self, topic, category, report=no_report):
            raise RuntimeError("Tavily is down")

    # Not swallowed by the agent: the handler saves it and the scheduler retries later
    with pytest.raises(RuntimeError, match="Tavily is down"):
        run(BrokenSearcher(), [ask_for("funding"), DONE])
