"""Gnani's Evon LLM turns the sources into a spoken briefing.

What we measured (see the README): Evon follows a length or a structure only loosely,
mirrors the prompt's format (bulleted instructions came back as bullets or were copied
into the script) and once fell into a loop repeating one line. So the instructions are
prose with the data in tags, and a looping script is rejected instead of being voiced.
A short script stays short: asking for more length on thin sources made Evon pad.
"""

import httpx

from podcast_agent.research.script_writer import ScriptWriter
from podcast_agent.research.searcher import Source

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


class ScriptError(Exception):
    """The writer returned a broken script; the episode is retried later."""


class EvonWriter(ScriptWriter):
    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    def write(self, topic: str, sources: list[Source]) -> str:
        """Often shorter than five minutes: see the module docstring."""
        response = httpx.post(
            "https://api.vachana.ai/v1/chat/completions",
            # Gnani's Cloudflare rejects some default client user agents
            headers={"X-API-Key-ID": self._api_key, "User-Agent": "podcast-agent/0.1"},
            json={
                "model": "evon-v3.5",
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": _user_prompt(topic, sources)},
                ],
                "max_tokens": 2000,  # a five-minute script is ~1,100 tokens
                # Off: with reasoning on, Evon spent all its tokens thinking and wrote nothing
                "reasoning_effort": "none",
            },
            timeout=120,
        )
        response.raise_for_status()
        choice = response.json()["choices"][0]
        script = clean(choice["message"]["content"])
        # Don't pay TTS for a script that was cut off or is stuck repeating a line
        if choice.get("finish_reason") == "length" or has_repeated_lines(script):
            raise ScriptError("the writer returned a cut-off or looping script")
        return script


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
