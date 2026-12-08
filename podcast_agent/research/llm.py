"""The LLM, as a LangChain chat model: Gnani's Evon or Google's Gemini."""

from langchain_core.language_models import BaseChatModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI

from podcast_agent.research.settings import ResearchSettings


def chat_model(settings: ResearchSettings) -> BaseChatModel:
    """The one LLM_PROVIDER picks."""
    if settings.llm_provider == "gemini":
        # Thinking at the lowest level: Gemini 3 and later can't turn it off
        return ChatGoogleGenerativeAI(
            model=settings.gemini_model,
            api_key=settings.gemini_api_key,
            thinking_level="minimal",
            timeout=60,
            max_retries=4,
        )
    # Evon copies OpenAI's API, but wants the key in its own header. Its Cloudflare rejects
    # some user agents.
    key = settings.gnani_api_key
    return ChatOpenAI(
        base_url="https://api.vachana.ai/v1",
        api_key=key,
        default_headers={"X-API-Key-ID": key, "User-Agent": "podcast-agent/0.1"},
        model="evon-v3.5",
        reasoning_effort="none",  # with it on, Evon only thought and wrote nothing
        max_tokens=2000,  # a script is ~1,100; Evon once looped until it was stopped
        timeout=60,
        max_retries=4,
    )
