import httpx

from podcast_agent.research.settings import settings


def search(topic: str) -> list[dict]:
    """News on the topic from the last 24 hours, from Tavily: [{title, url, published,
    content}]."""
    response = httpx.post(
        "https://api.tavily.com/search",
        headers={"Authorization": f"Bearer {settings.tavily_api_key}"},
        json={
            "query": topic,
            "topic": "news",
            "time_range": "day",  # published in the last 24 hours
            # Up to 3 chunks of ~800 characters per source (basic: ~500), more
            # relevant, for 2 Tavily credits per search instead of 1
            "search_depth": "advanced",
            "max_results": 10,
        },
        timeout=60,
    )
    response.raise_for_status()
    return [
        {
            "title": r["title"],
            "url": r["url"],
            "published": r.get("published_date"),
            "content": r["content"],
        }
        for r in response.json()["results"]
    ]
