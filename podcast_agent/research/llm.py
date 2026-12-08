"""The LLM as a LangChain chat model: Gnani's Evon or Google's Gemini, LLM_PROVIDER picks
one. The rest of the code uses either the same way."""

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI

# Retried by LangChain, with growing waits: rate limits (429), server errors, timeouts.
# Together about 5 minutes at most, less than the 10 after which the scheduler tries again.
RETRIES = {"timeout": 60, "max_retries": 4}


def evon(api_key: str) -> ChatOpenAI:
    """Gnani's Evon, over its OpenAI-compatible API. Reasoning off: with it on, Evon spent all its tokens thinking and
    wrote nothing. Its daily token quota is 100,000."""
    return ChatOpenAI(
        base_url="https://api.vachana.ai/v1",
        api_key=api_key,
        # Gnani wants the key in its own header, and its Cloudflare rejects some default
        # user agents
        default_headers={"X-API-Key-ID": api_key, "User-Agent": "podcast-agent/0.1"},
        model="evon-v3.5",
        reasoning_effort="none",
        max_tokens=2000,  # a five-minute script is ~1,100; it once looped until it was stopped
        **RETRIES,
    )


def gemini(api_key: str, model: str) -> ChatGoogleGenerativeAI:
    """Google's Gemini. Not over its OpenAI-compatible API: Gemini signs its tool calls and
    wants the signature back, which LangChain's OpenAI model drops.

    Thinking can't be turned off on Gemini 3 and later, so it runs at the lowest level. No
    output limit: the thinking counts too, so it could cut the answer short."""
    return ChatGoogleGenerativeAI(model=model, api_key=api_key, thinking_level="minimal", **RETRIES)
