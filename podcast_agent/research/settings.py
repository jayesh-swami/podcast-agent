from typing import Literal

from podcast_agent.common.settings import CommonSettings


class ResearchSettings(CommonSettings):
    tavily_api_key: str = ""
    # The LLM for the research agent and the writer: Gnani's Evon, or Gemini when
    # Evon's daily quota is used up
    llm_provider: Literal["evon", "gemini"] = "evon"
    gnani_api_key: str = ""
    llm_api_key: str = ""  # the Gemini key (Evon uses GNANI_API_KEY)
    gemini_model: str = "gemini-3.5-flash-lite"
    # fake: no API calls, canned results after a delay. For load tests and local dev.
    providers: Literal["real", "fake"] = "real"


settings = ResearchSettings()
