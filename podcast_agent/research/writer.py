import httpx

from podcast_agent.research.settings import settings

# About five minutes when spoken: the TTS voice reads ~14.6 characters a second
# (measured), so ~4,400 characters, roughly 700 words.
TARGET_WORDS = 700

SYSTEM_PROMPT = (
    "You are the host of a daily audio news briefing. Always respond in English. "
    "Output only the words to be spoken: no title, no preamble, no lists, no markdown. "
    "Use only facts from the sources given. Cite outlets the way a radio host would, "
    'for example "according to TechCrunch". If the sources say little about the topic, '
    "say so briefly instead of inventing news. Don't give yourself a name."
)


def write_script(topic: str, sources: list[dict]) -> str:
    """A spoken script of about TARGET_WORDS words, written by Gnani's Evon LLM."""
    numbered = "\n\n".join(
        f"[{i}] {s['title']} ({s['url']}, published {s['published'] or 'unknown'})\n{s['content']}"
        for i, s in enumerate(sources, 1)
    )
    response = httpx.post(
        "https://api.vachana.ai/v1/chat/completions",
        # Gnani's Cloudflare rejects some default client user agents
        headers={"X-API-Key-ID": settings.gnani_api_key, "User-Agent": "podcast-agent/0.1"},
        json={
            "model": "evon-v3.5",
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"Topic: {topic}\n\nSources:\n{numbered}\n\n"
                    f"Write the briefing: {TARGET_WORDS} words, about five minutes spoken. "
                    "Open with a one-line greeting, give each relevant story its own paragraph "
                    "with context and why it matters, and close with a short sign-off.",
                },
            ],
            "max_tokens": 2000,
            "reasoning_effort": "none",
        },
        timeout=120,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"].strip()
