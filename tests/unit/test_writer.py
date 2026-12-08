import pytest
from langchain_core.language_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from podcast_agent.research.searcher import Source
from podcast_agent.research.writers.llm import LlmWriter, ScriptError, clean, has_repeated_lines

SOURCES = [Source("A title", "https://example.com", None, "The article.")]


def write(text: str, finish_reason: str = "stop") -> str:
    """What the writer makes of an LLM's reply."""
    reply = AIMessage(text, response_metadata={"finish_reason": finish_reason})
    return LlmWriter(GenericFakeChatModel(messages=iter([reply]))).write("a topic", SOURCES)


def test_script_is_the_reply_cleaned():
    assert write("- Hello.\n\n- Story one.") == "Hello.\n\nStory one."


@pytest.mark.parametrize("evons_or_geminis_word", ["length", "MAX_TOKENS"])
def test_cut_off_script_is_rejected(evons_or_geminis_word):
    with pytest.raises(ScriptError):
        write("Hello. Story one is ab", finish_reason=evons_or_geminis_word)


def test_empty_script_is_rejected():
    with pytest.raises(ScriptError):
        write("")


def test_clean_drops_bullets_and_blank_lines():
    assert (
        clean("- Hello.\n\n* Story one.\n•Story two.\n\n\n") == "Hello.\n\nStory one.\n\nStory two."
    )


def test_repeated_lines_found():
    looped = "Intro.\n\nThe government invites startups.\n\nThe government invites startups."
    assert has_repeated_lines(looped)


def test_distinct_lines_pass():
    assert not has_repeated_lines("Intro.\n\nStory one.\n\nStory two.")
