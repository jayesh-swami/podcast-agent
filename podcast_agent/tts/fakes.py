"""Stand-in for Gnani TTS: no API call or cost. Returns one second of silence after
the measured time per chunk: a real five-minute script took 14 s for 3 chunks."""

import time
from pathlib import Path

SECONDS_PER_CHUNK = 4.6
SILENCE = (Path(__file__).parent / "silence.mp3").read_bytes()  # same mp3 format as Gnani's


def synthesize(text: str) -> bytes:
    time.sleep(SECONDS_PER_CHUNK)
    return SILENCE
