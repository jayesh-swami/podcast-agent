"""The searcher interface: a topic in, today's sources out. Implementations are in
searchers/ (Tavily, and a fake for load tests)."""

from abc import ABC, abstractmethod
from collections.abc import Callable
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


# Tells the waiting user what is going on, in words
Report = Callable[[str], None]


def no_report(step: str) -> None:
    pass


class Searcher(ABC):
    @abstractmethod
    def search(self, topic: str, category: str, report: Report = no_report) -> list[Source]:
        """Sources on the topic from the last 24 hours, most relevant first."""


def count_articles(sources: list[Source]) -> str:
    return "1 article" if len(sources) == 1 else f"{len(sources)} articles"
