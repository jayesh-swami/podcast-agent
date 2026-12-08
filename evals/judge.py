"""The judge: a second, stronger LLM reads a script next to its articles. It has to quote what
it talks about, and our code checks that the quotes are real. Without that, it once listed
off-topic articles the script never mentioned."""

import re

from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

from podcast_agent.research.searcher import Source
from podcast_agent.research.settings import settings

MODEL = "gemini-3.6-flash"  # not the writer's: a model shouldn't mark its own work

PROMPT = """You check a news podcast script against the articles it was written from.

List every claim in the script that can be checked: what happened, who, how much, when. Split \
a sentence that makes several claims. Leave out greetings, opinions and general remarks.

A claim is supported only if the articles below say it. What you know yourself does not count. \
The script spells numbers out, so "two hundred million dollars" matches "$200M". Be strict: if a \
detail such as a date, a number or a name is missing from the articles, it is not supported.

<topic>{topic}</topic>

<articles>
{articles}
</articles>

<script>
{script}
</script>"""


class Claim(BaseModel):
    claim: str = Field(description="The claim, in a few words")
    supported: bool
    quote: str = Field(
        description="5 to 15 words copied exactly from the article that says it; empty if none"
    )


class Verdict(BaseModel):
    claims: list[Claim]
    off_topic: list[str] = Field(
        description="For each story in the script that isn't about the topic: "
        "5 to 15 words copied exactly from the script"
    )


SECOND_LOOK = """Someone checked claims from a podcast script and says the articles below don't \
support these. That is often wrong. Look for each one again. It is supported only if you can \
copy the words that say it, and every detail in the claim fits them.

<articles>
{articles}
</articles>

<claims>
{claims}
</claims>"""


class SecondLook(BaseModel):
    claims: list[Claim]


def judge(topic: str, sources: list[Source], script: str) -> Verdict:
    """Check every claim -> look again for the rejected ones."""
    articles = text_of(sources)
    verdict = _ask(Verdict, PROMPT.format(topic=topic, articles=articles, script=script))
    return verdict.model_copy(update={"claims": look_again(verdict.claims, articles)})


def look_again(claims: list[Claim], articles: str) -> list[Claim]:
    """Of the first 10 claims the judge rejected, at least 6 were in the articles."""
    accepted = [c for c in claims if c.supported]
    rejected = [c for c in claims if not c.supported]
    if not rejected:
        return claims
    listed = "\n".join(f"- {c.claim}" for c in rejected)
    second = _ask(SecondLook, SECOND_LOOK.format(articles=articles, claims=listed)).claims
    found = {c.claim: c for c in second if c.supported and is_in(c.quote, articles)}
    return accepted + [found.get(c.claim, c) for c in rejected]


def text_of(sources: list[Source]) -> str:
    return "\n\n".join(f"[{s.title}, {s.published or 'no date'}]\n{s.content}" for s in sources)


def _ask[T: BaseModel](answer: type[T], prompt: str) -> T:
    model = ChatGoogleGenerativeAI(
        model=MODEL, api_key=settings.gemini_api_key, thinking_level="low", timeout=120
    )
    return model.with_structured_output(answer).invoke(prompt)


def is_in(quote: str, text: str) -> bool:
    """Whether the text has this quote, whatever the punctuation and capitals."""
    return bool(quote) and _words(quote) in _words(text)


def _words(text: str) -> str:
    return " ".join(re.findall(r"\w+", text.lower()))
