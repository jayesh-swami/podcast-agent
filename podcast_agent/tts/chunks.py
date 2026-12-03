import re

# Gnani TTS takes at most 2,048 characters per request; stay a little under.
MAX_CHARS = 2000


def split_script(script: str, max_chars: int = MAX_CHARS) -> list[str]:
    """Split at sentence ends into chunks of at most max_chars, so no request
    cuts a sentence in half. A single longer sentence is split at spaces."""
    chunks: list[str] = []
    current = ""
    for sentence in re.split(r"(?<=[.!?])\s+", script.strip()):
        while len(sentence) > max_chars:  # rare: a run-on sentence
            cut = sentence.rfind(" ", 0, max_chars)
            cut = cut if cut > 0 else max_chars
            chunks, current = _flush(chunks, current), ""
            chunks.append(sentence[:cut])
            sentence = sentence[cut:].strip()
        if current and len(current) + 1 + len(sentence) > max_chars:
            chunks, current = _flush(chunks, current), ""
        current = f"{current} {sentence}" if current else sentence
    return _flush(chunks, current)


def _flush(chunks: list[str], current: str) -> list[str]:
    return chunks + [current] if current else chunks
