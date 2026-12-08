"""The script writer, with a scripted LLM."""

import pytest
from langchain.agents.middleware.model_call_limit import ModelCallLimitExceededError
from langchain_core.messages import AIMessage

from podcast_agent.research.searcher import Source
from podcast_agent.research.writers.llm import LlmWriter, clean, has_repeated_lines
from tests.unit.scripted_model import ScriptedModel

SOURCES = [Source("A title", "https://example.com", None, "The article.")]
LOOPING = "Story one.\n\nStory one."


def script(text: str) -> AIMessage:
    """A reply that hands in this script."""
    return AIMessage("", tool_calls=[{"name": "Script", "args": {"text": text}, "id": "1"}])


def write(*replies: AIMessage) -> str:
    return LlmWriter(ScriptedModel(messages=iter(replies))).write("a topic", SOURCES)


def test_script_is_cleaned_and_used():
    assert write(script("- Hello.\n\n- Story one.")) == "Hello.\n\nStory one."


@pytest.mark.parametrize(
    "bad", [script(LOOPING), script(""), AIMessage("A script, but not handed in.")]
)
def test_bad_reply_gets_one_rewrite(bad):
    assert write(bad, script("Story one.\n\nBye.")) == "Story one.\n\nBye."
    with pytest.raises(ModelCallLimitExceededError):
        write(bad, bad, script("Too late."))


def test_clean_drops_bullets_and_blank_lines():
    assert (
        clean("- Hello.\n\n* Story one.\n•Story two.\n\n\n") == "Hello.\n\nStory one.\n\nStory two."
    )


def test_repeated_lines_found():
    looped = "Intro.\n\nThe government invites startups.\n\nThe government invites startups."
    assert has_repeated_lines(looped)


def test_distinct_lines_pass():
    assert not has_repeated_lines("Intro.\n\nStory one.\n\nStory two.")
