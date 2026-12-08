"""A stand-in for Tavily: no API call or cost, canned sources after a delay."""

import time

from podcast_agent.research.searcher import Report, Searcher, Source, no_report


class FakeSearcher(Searcher):
    # With FakeWriter's 5 s, 8 s of research: between the two real runs we measured
    # (6 s and 9.5 s).
    def __init__(self, seconds: float = 3) -> None:
        self._seconds = seconds

    def search(self, topic: str, category: str, report: Report = no_report) -> list[Source]:
        time.sleep(self._seconds)
        report(f"Searched for “{topic}” and found 3 articles")
        return [
            Source(f"Fake source {i} on {topic}", f"https://example.com/{i}", None, "Fake content.")
            for i in range(1, 4)
        ]
