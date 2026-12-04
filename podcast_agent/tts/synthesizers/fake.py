"""A stand-in for Gnani TTS: no API call or cost. One second of silence after the
measured time per chunk (a real five-minute script took 14 s for 3 chunks)."""

import time
from pathlib import Path

from podcast_agent.tts.synthesizer import Synthesizer

SILENCE = (Path(__file__).parents[1] / "silence.mp3").read_bytes()  # same format as Gnani's


class FakeSynthesizer(Synthesizer):
    def __init__(self, seconds_per_chunk: float = 4.6) -> None:
        self._seconds = seconds_per_chunk

    def synthesize(self, text: str) -> bytes:
        time.sleep(self._seconds)
        return SILENCE
