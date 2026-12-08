"""The script writer, with a scripted LLM."""

import pytest
from langchain.agents.middleware.model_call_limit import ModelCallLimitExceededError
from langchain_core.messages import AIMessage

from podcast_agent.research.searcher import Source
from podcast_agent.research.writers.llm import (
    MAX_TRIES,
    LlmWriter,
    ScriptError,
    clean,
    has_repeated_lines,
)
from tests.unit.scripted_model import ScriptedModel

SOURCES = [Source("A title", "https://example.com", None, "The article.")]
LOOPING = "Story one.\n\nStory one."


def hand_in(script: str) -> AIMessage:
    """A reply that hands the script in through the tool."""
    call = {"name": "submit_script", "args": {"script": script}, "id": script}
    return AIMessage("", tool_calls=[call])


def say(text: str, finish_reason: str = "stop") -> AIMessage:
    """A reply that is only text."""
    return AIMessage(text, response_metadata={"finish_reason": finish_reason})


def write(*replies: AIMessage) -> str:
    return LlmWriter(ScriptedModel(messages=iter(replies))).write("a topic", SOURCES)


def test_script_handed_in_is_cleaned_and_used():
    # One reply only: a second LLM call would fail, there is nothing left to say
    assert write(hand_in("- Hello.\n\n- Story one.")) == "Hello.\n\nStory one."


def test_rejected_script_is_rewritten():
    assert write(hand_in(LOOPING), hand_in("Story one.\n\nBye.")) == "Story one.\n\nBye."


def test_rewrites_are_limited():
    with pytest.raises(ModelCallLimitExceededError):
        write(*(hand_in(LOOPING) for _ in range(MAX_TRIES + 1)))


def test_excuse_after_a_rejection_is_not_taken_for_the_script():
    with pytest.raises(ScriptError):
        write(hand_in(LOOPING), say("Sorry, I can't fix that."))


def test_script_not_handed_in_is_used_if_it_is_fine():
    assert write(say("Hello.\n\nStory one.")) == "Hello.\n\nStory one."


@pytest.mark.parametrize("text", ["", LOOPING])
def test_broken_script_not_handed_in_is_rejected(text):
    with pytest.raises(ScriptError):
        write(say(text))


@pytest.mark.parametrize("evons_or_geminis_word", ["length", "MAX_TOKENS"])
def test_cut_off_script_is_rejected(evons_or_geminis_word):
    with pytest.raises(ScriptError):
        write(say("Hello. Story one is ab", evons_or_geminis_word))


def test_clean_drops_bullets_and_blank_lines():
    assert (
        clean("- Hello.\n\n* Story one.\n•Story two.\n\n\n") == "Hello.\n\nStory one.\n\nStory two."
    )


def test_repeated_lines_found():
    looped = "Intro.\n\nThe government invites startups.\n\nThe government invites startups."
    assert has_repeated_lines(looped)


def test_distinct_lines_pass():
    assert not has_repeated_lines("Intro.\n\nStory one.\n\nStory two.")
