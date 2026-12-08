"""Tavily: web search made for LLMs, returning the text of each result."""

import httpx

from podcast_agent.research.searcher import Report, Searcher, Source, no_report

# Social media and forums: mostly reposts and stubs, rarely the original article.
EXCLUDE_DOMAINS = [
    "facebook.com",
    "instagram.com",
    "linkedin.com",
    "reddit.com",
    "quora.com",
    "pinterest.com",
    "tiktok.com",
    "threads.net",
]
# Shorter results are stubs (a title and a line), too thin to tell a story from.
MIN_CONTENT_CHARS = 300


class TavilySearcher(Searcher):
    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    def search(self, topic: str, report: Report = no_report) -> list[Source]:
        response = httpx.post(
            "https://api.tavily.com/search",
            headers={"Authorization": f"Bearer {self._api_key}"},
            json={
                "query": topic,
                # Not "news" or "finance": on 5 topics, general found 32 articles that were on
                # topic, news 12 and finance 2
                "topic": "general",
                "time_range": "day",  # published in the last 24 hours
                # Up to 3 chunks of ~800 characters per source (basic: ~500), more
                # relevant, for 2 Tavily credits per search instead of 1
                "search_depth": "advanced",
                "max_results": 10,
                "include_published_date": True,  # only automatic for the news topic
                "exclude_domains": EXCLUDE_DOMAINS,
            },
            timeout=60,
        )
        response.raise_for_status()
        results = [r for r in response.json()["results"] if len(r["content"]) >= MIN_CONTENT_CHARS]
        # The writer covers the sources in the order given, so the most relevant go first
        results.sort(key=lambda r: r.get("score", 0), reverse=True)
        return [
            Source(r["title"], r["url"], r.get("published_date"), r["content"]) for r in results
        ]
