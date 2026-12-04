"""Gnani's Evon LLM over its OpenAI-compatible chat API. Used by the research agent and
the script writer."""

import logging
import time

import httpx

logger = logging.getLogger("research")

URL = "https://api.vachana.ai/v1/chat/completions"
# A 429 is retried after 2, 4 and 8 s, except when the daily token quota is used up:
# waiting seconds won't help then, so it fails and the scheduler retries the episode later.
RETRY_DELAYS_S = (2, 4, 8)


def chat(api_key: str, payload: dict, timeout: float) -> dict:
    """The first choice of a chat completion: its message and finish_reason."""
    for delay in (*RETRY_DELAYS_S, None):
        response = httpx.post(
            URL,
            # Gnani's Cloudflare rejects some default client user agents
            headers={"X-API-Key-ID": api_key, "User-Agent": "podcast-agent/0.1"},
            json={"model": "evon-v3.5", **payload},
            timeout=timeout,
        )
        if response.status_code != 429 or delay is None or "daily_token_quota" in response.text:
            break
        logger.info("Evon 429 (%s), retrying in %d s", response.text[:200], delay)
        time.sleep(delay)
    response.raise_for_status()
    return response.json()["choices"][0]
