"""How good are the scripts? Writes several on saved articles and scores them.

    make eval-articles    # once: let the agent find articles for each topic, and save them
    make eval             # write the scripts and score them

Not a test: it calls the real LLMs, costs money and gives a score instead of pass or fail.
The articles are saved so that every run writes from the same ones. They stay out of git,
because they are other people's texts.
"""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from evals.judge import is_in, judge, text_of
from podcast_agent.research.llm import chat_model
from podcast_agent.research.searcher import Source
from podcast_agent.research.searchers.agent import AgentSearcher
from podcast_agent.research.searchers.tavily import TavilySearcher
from podcast_agent.research.settings import settings
from podcast_agent.research.writers.llm import LlmWriter

TOPICS = {
    "Startup funding in Bengaluru": "finance",
    "AI regulation in Europe": "news",
    "New space missions": "news",
    "Indian stock market today": "finance",
    "Indian cricket team": "news",
}
SCRIPTS_PER_TOPIC = 3
CHARS_PER_MINUTE = 14.6 * 60  # measured on Gnani's voice
GOOD_MINUTES = (4, 6)

DATA = Path(__file__).parent / "data"
ARTICLES, RESULTS = DATA / "articles.json", DATA / "results.json"


def save_articles() -> None:
    searcher = AgentSearcher(chat_model(settings), TavilySearcher(settings.tavily_api_key))
    found = {topic: searcher.search(topic, category) for topic, category in TOPICS.items()}
    DATA.mkdir(exist_ok=True)
    ARTICLES.write_text(json.dumps({t: [vars(s) for s in ss] for t, ss in found.items()}, indent=1))
    for topic, sources in found.items():
        print(f"{topic}: {len(sources)} articles")


def score(topic: str, sources: list[Source]) -> dict:
    """One script and what the judge says about it."""
    script = LlmWriter(chat_model(settings)).write(topic, sources)
    verdict = judge(topic, sources, script)
    articles = text_of(sources)
    return {
        "topic": topic,
        "minutes": round(len(script) / CHARS_PER_MINUTE, 1),
        "off_topic": [quote for quote in verdict.off_topic if is_in(quote, script)],
        "claims": [
            {**c.model_dump(), "real_quote": is_in(c.quote, articles)} for c in verdict.claims
        ],
        "script": script,
    }


def main() -> None:
    saved = json.loads(ARTICLES.read_text())
    jobs = [
        (topic, [Source(**s) for s in sources])
        for topic, sources in saved.items()
        for _ in range(SCRIPTS_PER_TOPIC)
    ]
    with ThreadPoolExecutor(5) as pool:
        results = list(pool.map(lambda job: score(*job), jobs))
    RESULTS.write_text(json.dumps(results, indent=1, ensure_ascii=False))
    report(results)


def report(results: list[dict]) -> None:
    print(f"{'Topic':30} {'Claims':>6} {'Backed':>7} {'Minutes':>15}  Off topic")
    for topic in dict.fromkeys(r["topic"] for r in results):
        rs = [r for r in results if r["topic"] == topic]
        claims, backed = count(rs)
        minutes = ", ".join(str(r["minutes"]) for r in rs)
        print(
            f"{topic:30} {claims:6} {backed / claims:7.0%} {minutes:>15}  {sum(len(r['off_topic']) for r in rs)}"
        )
    claims, backed = count(results)
    good_length = [r for r in results if GOOD_MINUTES[0] <= r["minutes"] <= GOOD_MINUTES[1]]
    print(f"\nBacked by the articles: {backed} of {claims} claims ({backed / claims:.0%})")
    print(
        f"Only on topic:          {sum(not r['off_topic'] for r in results)} of {len(results)} scripts"
    )
    print(f"4 to 6 minutes:         {len(good_length)} of {len(results)} scripts")
    unbacked = [(r["topic"], c) for r in results for c in r["claims"] if not c["supported"]]
    print(f"\nNot in the articles ({len(unbacked)}):")
    for topic, c in unbacked:
        print(f"  [{topic}] {c['claim']}")
    made_up = [c for r in results for c in r["claims"] if c["supported"] and not c["real_quote"]]
    print(
        f"\nAccepted, but the judge's quote isn't in the articles ({len(made_up)}): check by hand"
    )
    for c in made_up:
        print(f"  {c['claim']}  <-  {c['quote']!r}")


def count(results: list[dict]) -> tuple[int, int]:
    """How many claims there are, and how many the judge accepted."""
    claims = [c for r in results for c in r["claims"]]
    return len(claims), sum(c["supported"] for c in claims)


if __name__ == "__main__":
    save_articles() if sys.argv[1:] == ["articles"] else main()
