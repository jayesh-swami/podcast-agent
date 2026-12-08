"""A stand-in for the LLM: no API call or cost, a fixed script after a delay."""

import time

from podcast_agent.research.script_writer import ScriptWriter
from podcast_agent.research.searcher import Source

# As long as the real five-minute script we measured (4,456 characters, 3 TTS chunks),
# so the TTS stage does the same work.
SCRIPT = ("This is a fake sentence for the load test, about as long as a real one. " * 100)[
    :4456
].strip()


class FakeWriter(ScriptWriter):
    def __init__(self, seconds: float = 5) -> None:
        self._seconds = seconds

    def write(self, topic: str, sources: list[Source]) -> str:
        time.sleep(self._seconds)
        return SCRIPT
