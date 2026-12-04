"""The searcher interface: a topic in, today's sources out. Implementations are in
searchers/ (Tavily, and a fake for load tests)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Source:
    title: str
    url: str
    published: str | None
    content: str

    def citation(self) -> dict:
        """What the episode keeps of it, to show on its page."""
        return {"title": self.title, "url": self.url, "published": self.published}


class Searcher(ABC):
    @abstractmethod
    def search(self, topic: str, category: str) -> list[Source]:
        """Sources on the topic from the last 24 hours, most relevant first."""
