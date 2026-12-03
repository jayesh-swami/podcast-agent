"""Smoke test for Gnani TTS: turn one paragraph into a wav file.

Usage: python scripts/tts_smoke.py OUT.wav [language] [voice]
Reads GNANI_API_KEY from the environment or from .env in the repo root.
"""

import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request

URL = "https://api.vachana.ai/api/v1/tts/inference"
ROOT = pathlib.Path(__file__).resolve().parent.parent


def api_key() -> str:
    if key := os.environ.get("GNANI_API_KEY"):
        return key
    for line in (ROOT / ".env").read_text().splitlines():
        if line.startswith("GNANI_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("GNANI_API_KEY not found")


def main() -> None:
    out = pathlib.Path(sys.argv[1])
    language = sys.argv[2] if len(sys.argv) > 2 else "en-IN"
    voice = sys.argv[3] if len(sys.argv) > 3 else "Shivani"
    body = {
        "text": "Good morning. Here is your daily briefing on startup funding "
        "announced in the last twenty four hours.",
        "voice": voice,
        "model": "timbre-v3.0",
        "language": language,
        "audio_config": {"sample_rate": 48000, "container": "wav"},
    }
    req = urllib.request.Request(
        URL,
        data=json.dumps(body).encode(),
        headers={
            "Content-Type": "application/json",
            "X-API-Key-ID": api_key(),
            # Cloudflare in front of the API rejects the default Python-urllib UA (error 1010).
            "User-Agent": "podcast-agent/0.1",
        },
        method="POST",
    )
    start = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = resp.read()
            ctype = resp.headers.get("Content-Type")
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read()[:500]!r}")
    out.write_bytes(data)
    print(
        f"status=200 content_type={ctype} bytes={len(data)} "
        f"seconds={time.monotonic() - start:.2f} -> {out}"
    )


if __name__ == "__main__":
    main()
