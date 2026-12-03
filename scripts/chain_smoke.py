"""One end-to-end run of the episode chain: search -> script -> mp3.

Usage: python scripts/chain_smoke.py OUT.mp3 ["topic"]
Keeps the script short (~30 s of audio) so a run costs about ₹1 of Gnani credits.
Reads GNANI_API_KEY and TAVILY_API_KEY from the environment or .env.
"""

import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
UA = "podcast-agent/0.1"  # Gnani's Cloudflare rejects the default Python-urllib UA


def env(name: str) -> str:
    if value := os.environ.get(name):
        return value
    for line in (ROOT / ".env").read_text().splitlines():
        if line.startswith(f"{name}="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit(f"{name} not found")


def post(url: str, body: dict, headers: dict) -> tuple[bytes, str]:
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "User-Agent": UA, **headers},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.read(), resp.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        sys.exit(f"{url} -> HTTP {e.code}: {e.read()[:500]!r}")


def search(topic: str) -> list[dict]:
    data, _ = post(
        "https://api.tavily.com/search",
        {"query": topic, "topic": "news", "days": 1, "max_results": 5},
        {"Authorization": f"Bearer {env('TAVILY_API_KEY')}"},
    )
    return json.loads(data)["results"]


def write_script(topic: str, results: list[dict]) -> tuple[str, dict]:
    sources = "\n\n".join(
        f"[{i}] {r['title']} ({r['url']}, published {r.get('published_date', 'unknown')})\n{r['content']}"
        for i, r in enumerate(results, 1)
    )
    body = {
        "model": "evon-v3.5",
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are the host of a short daily audio briefing. Always respond in English. "
                    "Output only the words to be spoken: no title, no preamble, no lists, no markdown. "
                    "Use only facts from the sources given. Mention the outlet when you cite a fact. "
                    "If the sources say little, say so briefly instead of inventing news."
                ),
            },
            {
                "role": "user",
                "content": f"Topic: {topic}\n\nSources:\n{sources}\n\n"
                "Write a spoken briefing of about 80 words.",
            },
        ],
        "max_tokens": 400,
        "reasoning_effort": "none",
    }
    data, _ = post(
        "https://api.vachana.ai/v1/chat/completions", body, {"X-API-Key-ID": env("GNANI_API_KEY")}
    )
    parsed = json.loads(data)
    return parsed["choices"][0]["message"]["content"].strip(), parsed.get("usage", {})


def tts(text: str) -> tuple[bytes, str]:
    return post(
        "https://api.vachana.ai/api/v1/tts/inference",
        {
            "text": text,
            "voice": "Sunaina",
            "model": "timbre-v3.0",
            "language": "en-IN",
            "audio_config": {"sample_rate": 24000, "container": "mp3", "bitrate": "64k"},
        },
        {"X-API-Key-ID": env("GNANI_API_KEY")},
    )


def main() -> None:
    out = pathlib.Path(sys.argv[1])
    topic = (
        sys.argv[2]
        if len(sys.argv) > 2
        else "Find all startup funding announced in the last 24 hours"
    )

    t = time.monotonic()
    results = search(topic)
    print(f"search: {len(results)} results in {time.monotonic() - t:.2f}s")
    for r in results:
        print(f"  - {r.get('published_date', '?')} | {r['title']} | {r['url']}")

    t = time.monotonic()
    script, usage = write_script(topic, results)
    print(
        f"\nscript: {len(script)} chars in {time.monotonic() - t:.2f}s, usage={usage}\n{script}\n"
    )
    if len(script) > 2048:
        sys.exit("script longer than the 2,048-char TTS limit; not sending")

    t = time.monotonic()
    audio, ctype = tts(script)
    out.write_bytes(audio)
    print(f"tts: {len(audio)} bytes, {ctype}, {time.monotonic() - t:.2f}s -> {out}")


if __name__ == "__main__":
    main()
