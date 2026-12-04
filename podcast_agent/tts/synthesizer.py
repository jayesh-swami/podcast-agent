"""The synthesizer interface: text in, mp3 out. Implementations are in synthesizers/
(Gnani TTS, and a fake for load tests)."""

from abc import ABC, abstractmethod


class Synthesizer(ABC):
    @abstractmethod
    def synthesize(self, text: str) -> bytes:
        """mp3 for one chunk of at most 2,048 characters. Constant-bitrate frames with
        no header, so the mp3s of consecutive chunks join by appending the bytes."""
