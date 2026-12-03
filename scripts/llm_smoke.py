"""Smoke test for Gnani Evon (OpenAI-compatible chat completions).

Usage: python scripts/llm_smoke.py
Reads GNANI_API_KEY from the environment or from .env in the repo root.
"""

import json
import sys
import time
import urllib.error
import urllib.request

from tts_smoke import api_key

URL = "https://api.vachana.ai/v1/chat/completions"


def main() -> None:
    body = {
        "model": "evon-v3.5",
        "messages": [
            {
                "role": "system",
                "content": "You write short spoken podcast intros. Always respond in English.",
            },
            {
                "role": "user",
                "content": "Write two sentences introducing a daily briefing on startup funding.",
            },
        ],
        "max_tokens": 200,
        "reasoning_effort": "none",
    }
    req = urllib.request.Request(
        URL,
        data=json.dumps(body).encode(),
        headers={
            "Content-Type": "application/json",
            "X-API-Key-ID": api_key(),
            "User-Agent": "podcast-agent/0.1",
        },
        method="POST",
    )
    start = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read()[:500]!r}")
    print(f"seconds={time.monotonic() - start:.2f} usage={data.get('usage')}")
    print(data["choices"][0]["message"]["content"])


if __name__ == "__main__":
    main()
