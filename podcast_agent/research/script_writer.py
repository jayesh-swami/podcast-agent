"""The script writer interface: sources in, a spoken script out. Implementations are in
writers/ (Gnani's Evon LLM, and a fake for load tests)."""

from abc import ABC, abstractmethod

from podcast_agent.research.searcher import Source


class ScriptWriter(ABC):
    @abstractmethod
    def write(self, topic: str, sources: list[Source]) -> str:
        """The words to be spoken, about five minutes."""
