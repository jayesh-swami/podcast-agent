"""Stand-ins for Tavily and Evon: no API calls or cost, a fixed delay each.
Together 8 s, between the two real research runs we measured (6 s and 9.5 s)."""

import time

SEARCH_SECONDS = 3
WRITE_SECONDS = 5


def search(topic: str, category: str) -> list[dict]:
    time.sleep(SEARCH_SECONDS)
    return [
        {
            "title": f"Fake source {i} on {topic}",
            "url": f"https://example.com/{i}",
            "published": None,
            "content": "Fake content.",
        }
        for i in range(1, 4)
    ]


def write_script(topic: str, sources: list[dict]) -> str:
    time.sleep(WRITE_SECONDS)
    # As long as the real five-minute script we measured (4,456 characters, 3 TTS
    # chunks), whatever the topic, so the TTS stage does the same work.
    sentence = "This is a fake sentence for the load test, about as long as a real one. "
    return (sentence * 100)[:4456].strip()
