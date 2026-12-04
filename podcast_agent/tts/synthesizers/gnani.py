"""Gnani TTS over its REST API: one request at a time per account."""

import time

import httpx

from podcast_agent.tts.synthesizer import Synthesizer

# Gnani allows 1 request per second per account, one at a time. The TTS worker runs as
# a single copy and sends its chunks one after another, so a pause between request
# starts is all the rate limiting needed.
MIN_SECONDS_BETWEEN_REQUESTS = 1.0


class GnaniSynthesizer(Synthesizer):
    def __init__(self, api_key: str, voice: str) -> None:
        self._api_key = api_key
        self._voice = voice
        self._last_request = 0.0

    def synthesize(self, text: str) -> bytes:
        wait = self._last_request + MIN_SECONDS_BETWEEN_REQUESTS - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        self._last_request = time.monotonic()
        response = httpx.post(
            "https://api.vachana.ai/api/v1/tts/inference",
            # Gnani's Cloudflare rejects some default client user agents
            headers={"X-API-Key-ID": self._api_key, "User-Agent": "podcast-agent/0.1"},
            json={
                "text": text,
                "voice": self._voice,
                "model": "timbre-v3.0",
                "language": "en-IN",
                "audio_config": {"sample_rate": 24000, "container": "mp3", "bitrate": "64k"},
            },
            timeout=120,
        )
        response.raise_for_status()
        return response.content
