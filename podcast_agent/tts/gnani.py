import time

import httpx

from podcast_agent.tts.settings import settings

# Gnani allows 1 request per second per account, one at a time. This worker runs as
# a single copy and sends its chunks one after another, so a pause between request
# starts is all the rate limiting needed.
MIN_SECONDS_BETWEEN_REQUESTS = 1.0
_last_request = 0.0


def synthesize(text: str) -> bytes:
    """mp3 for up to 2,048 characters. Constant-bitrate frames with no header, so the
    mp3s of consecutive chunks can be joined by appending the bytes."""
    global _last_request
    wait = _last_request + MIN_SECONDS_BETWEEN_REQUESTS - time.monotonic()
    if wait > 0:
        time.sleep(wait)
    _last_request = time.monotonic()
    response = httpx.post(
        "https://api.vachana.ai/api/v1/tts/inference",
        # Gnani's Cloudflare rejects some default client user agents
        headers={"X-API-Key-ID": settings.gnani_api_key, "User-Agent": "podcast-agent/0.1"},
        json={
            "text": text,
            "voice": settings.tts_voice,
            "model": "timbre-v3.0",
            "language": "en-IN",
            "audio_config": {"sample_rate": 24000, "container": "mp3", "bitrate": "64k"},
        },
        timeout=120,
    )
    response.raise_for_status()
    return response.content
