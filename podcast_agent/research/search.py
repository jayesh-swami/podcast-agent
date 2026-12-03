import httpx

from podcast_agent.research.settings import settings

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


def search(topic: str, category: str) -> list[dict]:
    """Sources on the topic from the last 24 hours, from Tavily, most relevant first:
    [{title, url, published, content}]. category is Tavily's search topic: news,
    finance or general."""
    response = httpx.post(
        "https://api.tavily.com/search",
        headers={"Authorization": f"Bearer {settings.tavily_api_key}"},
        json={
            "query": topic,
            "topic": category,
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
        {
            "title": r["title"],
            "url": r["url"],
            "published": r.get("published_date"),
            "content": r["content"],
        }
        for r in results
    ]
