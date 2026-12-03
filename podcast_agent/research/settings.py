from typing import Literal

from podcast_agent.common.settings import CommonSettings


class ResearchSettings(CommonSettings):
    tavily_api_key: str = ""
    gnani_api_key: str = ""
    # fake: no API calls, canned results after a delay. For load tests and local dev.
    providers: Literal["real", "fake"] = "real"


settings = ResearchSettings()
