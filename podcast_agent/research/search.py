import httpx

from podcast_agent.research.settings import settings


def search(topic: str) -> list[dict]:
    """Recent news on the topic from Tavily: [{title, url, published, content}]."""
    response = httpx.post(
        "https://api.tavily.com/search",
        headers={"Authorization": f"Bearer {settings.tavily_api_key}"},
        json={"query": topic, "topic": "news", "days": 1, "max_results": 10},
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
