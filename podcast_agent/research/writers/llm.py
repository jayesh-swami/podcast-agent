"""The LLM (Evon or Gemini) turns the sources into a spoken briefing. The prompt was
tuned on Evon.

What we measured on Evon (see the README): Evon follows a length or a structure only loosely,
mirrors the prompt's format (bulleted instructions came back as bullets or were copied
into the script) and once fell into a loop repeating one line. So the instructions are
prose with the data in tags, and a looping script is rejected instead of being voiced.
The LLM hands its script in through a tool that checks it, so it can fix a rejected one.
A short script stays short: asking for more length on thin sources made Evon pad.
"""

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, before_model
from langchain.messages import ToolMessage
from langchain.tools import tool
from langchain_core.language_models import BaseChatModel

from podcast_agent.research.script_writer import ScriptWriter
from podcast_agent.research.searcher import Source

SYSTEM_PROMPT = (
    "You are the host of a daily audio news briefing. Always respond in English. "
    "Output only the words to be spoken: no title, no preamble, no lists, no markdown. "
    "Use only facts from the sources given. Cite outlets the way a radio host would, "
    'for example "according to TechCrunch". If the sources say little about the topic, '
    "say so briefly instead of inventing news. Don't give yourself a name. "
    "When the script is finished, hand it in with the submit_script tool. If it is rejected, "
    "fix the problem and hand it in again."
)

MAX_TRIES = 2  # LLM calls per script: the first and one rewrite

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


# Why the LLM stopped, when it's because of the output limit: Evon's word and Gemini's
CUT_OFF = ("length", "MAX_TOKENS")


class ScriptError(Exception):
    """The writer returned a broken script; the episode is retried later."""


# Returns two things: the answer for the LLM, and the script if it's fine (the "artifact"),
# which stays with the message for us
@tool(response_format="content_and_artifact")
def submit_script(script: str) -> tuple[str, str | None]:
    """Hand in the finished script: every word to be spoken, as paragraphs separated by
    blank lines."""
    script = clean(script)
    if problem := find_problem(script):
        return f"Rejected: {problem}.", None
    return "Accepted.", script


@before_model(can_jump_to=["end"])
def stop_when_accepted(state, runtime) -> dict | None:
    """Runs before each LLM call: not needed once a script is accepted."""
    return {"jump_to": "end"} if _accepted(state["messages"][-1]) else None


class LlmWriter(ScriptWriter):
    def __init__(self, model: BaseChatModel) -> None:
        self._agent = create_agent(
            model,
            tools=[submit_script],
            system_prompt=SYSTEM_PROMPT,
            middleware=[
                stop_when_accepted,
                ModelCallLimitMiddleware(run_limit=MAX_TRIES, exit_behavior="error"),
            ],
        )

    def write(self, topic: str, sources: list[Source]) -> str:
        """Let the agent write until submit_script accepts it. Often shorter than five
        minutes: see the module docstring."""
        result = self._agent.invoke({"messages": [("user", _user_prompt(topic, sources))]})
        _, *replies = result["messages"]
        if script := _accepted(replies[-1]):
            return script
        if len(replies) > 1:
            raise ScriptError("the writer gave up after its script was rejected")
        # It answered with the script instead of handing it in: check that one ourselves
        script = clean(replies[0].text)
        if replies[0].response_metadata.get("finish_reason") in CUT_OFF:
            raise ScriptError("the script is cut off")
        if problem := find_problem(script):
            raise ScriptError(problem)
        return script


def find_problem(script: str) -> str | None:
    """Why it's not worth paying TTS for, if it isn't."""
    if not script:
        return "the script is empty"
    if has_repeated_lines(script):
        return "a paragraph appears more than once"
    return None


def _accepted(message) -> str | None:
    """The script, if this message is submit_script accepting one."""
    return message.artifact if isinstance(message, ToolMessage) else None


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
