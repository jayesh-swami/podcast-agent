"""The LLM turns the sources into a spoken briefing, and rewrites it if our check rejects it.

The prompt was tuned on Evon, which mirrors its format (bulleted instructions came back as
bullets in the script), so the instructions are prose, with the data in tags. A short script
stays short: asking for more length on thin sources made Evon pad. See the README.
"""

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware
from langchain.agents.structured_output import ToolStrategy
from langchain_core.language_models import BaseChatModel
from pydantic import BaseModel, Field, field_validator

from podcast_agent.research.script_writer import ScriptWriter
from podcast_agent.research.searcher import Source

MAX_LLM_CALLS = 2  # the script and one rewrite

SYSTEM_PROMPT = (
    "You are the host of a daily audio news briefing. Always respond in English. "
    "Output only the words to be spoken: no title, no preamble, no lists, no markdown. "
    "Use only facts from the sources given. Cite outlets the way a radio host would, "
    'for example "according to TechCrunch". If the sources say little about the topic, '
    "say so briefly instead of inventing news. Don't give yourself a name."
)

# A structure instead of a word count, which Evon ignored. Prose, not bullets.
INSTRUCTION = (
    "Write the script of today's briefing on the topic above, about five minutes when spoken. "
    "Begin directly with a greeting of one or two sentences that names the topic. Then cover "
    "the five stories in the sources that are most relevant to the topic, most important first, "
    "and leave out sources that are off-topic. Give each story its own paragraph of five to "
    "seven sentences that says what happened, who is involved, the key numbers, the background, "
    "and why it matters to the listener. End with two or three sentences that tie the stories "
    "together, followed by a short sign-off. Write everything as plain spoken sentences in "
    "paragraphs."
)


class Script(BaseModel):
    """The finished script."""

    text: str = Field(description="Every word to be spoken, in paragraphs with blank lines between")

    @field_validator("text")
    @classmethod
    def check(cls, text: str) -> str:
        """Don't pay TTS for a broken script. LangChain shows the LLM the error, so it can
        try again."""
        text = clean(text)
        if not text:
            raise ValueError("the script is empty")
        if has_repeated_lines(text):
            raise ValueError("a paragraph appears more than once")
        return text


class LlmWriter(ScriptWriter):
    def __init__(self, model: BaseChatModel) -> None:
        self._agent = create_agent(
            model,
            system_prompt=SYSTEM_PROMPT,
            response_format=ToolStrategy(Script),  # the LLM answers by calling Script as a tool
            middleware=[ModelCallLimitMiddleware(run_limit=MAX_LLM_CALLS, exit_behavior="error")],
        )

    def write(self, topic: str, sources: list[Source]) -> str:
        result = self._agent.invoke({"messages": [("user", _user_prompt(topic, sources))]})
        return result["structured_response"].text


def _user_prompt(topic: str, sources: list[Source]) -> str:
    numbered = "\n\n".join(
        f"[{i}] {s.title} ({s.url}, published {s.published or 'unknown'})\n{s.content}"
        for i, s in enumerate(sources, 1)
    )
    return f"<topic>{topic}</topic>\n\n<sources>\n{numbered}\n</sources>\n\n{INSTRUCTION}"


def clean(script: str) -> str:
    """Drop bullet markers and blank lines; one paragraph per line."""
    lines = [line.strip().lstrip("-*•").strip() for line in script.strip().splitlines()]
    return "\n\n".join(line for line in lines if line)


def has_repeated_lines(script: str) -> bool:
    """The loop we saw: the same line again and again until the token limit."""
    lines = [line for line in script.splitlines() if line.strip()]
    return len(lines) != len(set(lines))
