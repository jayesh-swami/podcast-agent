"""Stand-in for Gnani TTS: no API call or cost. Returns one second of silence after
a fixed delay, a rough guess for load tests, not a measurement."""

import time
from pathlib import Path

SECONDS_PER_CHUNK = 3
SILENCE = (Path(__file__).parent / "silence.mp3").read_bytes()  # same mp3 format as Gnani's


def synthesize(text: str) -> bytes:
    time.sleep(SECONDS_PER_CHUNK)
    return SILENCE
