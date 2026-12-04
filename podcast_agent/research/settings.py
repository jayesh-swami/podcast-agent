from typing import Literal

from podcast_agent.common.settings import CommonSettings


class ResearchSettings(CommonSettings):
    tavily_api_key: str = ""
    # The LLM for the research agent and the writer: Gnani's Evon, or Gemini when
    # Evon's daily quota is used up
    llm_provider: Literal["evon", "gemini"] = "evon"
    gnani_api_key: str = ""  # for Evon
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"


settings = ResearchSettings()
