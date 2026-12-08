"""Gnani TTS over its WebSocket API, one connection per chunk of text. Gnani allows 20 at
once per account."""

import base64
import json

from websockets.sync.client import connect

from podcast_agent.tts.synthesizer import Synthesizer

URL = "wss://api.vachana.ai/api/v1/tts"
TIMEOUT_S = 60  # for each message; a chunk's first audio took 0.8 s


class TtsError(Exception):
    """Gnani couldn't voice the text; the episode is retried later."""


class GnaniSynthesizer(Synthesizer):
    def __init__(self, api_key: str, voice: str) -> None:
        self._api_key = api_key
        self._voice = voice

    def synthesize(self, text: str) -> bytes:
        """Connect -> send the text -> collect the audio as it arrives."""
        request = {
            "text": text,
            "voice": self._voice,
            "model": "timbre-v3.0",
            "language": "en-IN",
            "audio_config": {"sample_rate": 24000, "container": "mp3", "bitrate": "64k"},
        }
        audio = b""
        with connect(
            URL,
            # Gnani's Cloudflare rejects some default client user agents
            additional_headers={"X-API-Key-ID": self._api_key},
            user_agent_header="podcast-agent/0.1",
        ) as socket:
            socket.send(json.dumps(request))
            while True:
                message = json.loads(socket.recv(timeout=TIMEOUT_S))
                if message["type"] == "audio":
                    audio += base64.b64decode(message["data"]["audio"])
                elif message["type"] == "error":
                    raise TtsError(message["message"])
                elif message["type"] == "complete":
                    return audio
