"""Stand-ins for Tavily and Evon: no API calls or cost, a fixed delay each.
The delays are rough guesses for load tests, not measurements."""

import time

SEARCH_SECONDS = 3
WRITE_SECONDS = 5


def search(topic: str) -> list[dict]:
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
    # About the length of a real five-minute script, so the TTS stage chunks it the same way
    return " ".join(f"This is fake sentence {i} about {topic}." for i in range(1, 56))
