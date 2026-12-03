from typing import Literal

from podcast_agent.common.settings import CommonSettings


class TtsSettings(CommonSettings):
    gnani_api_key: str = ""
    tts_voice: str = "Sunaina"  # one of Gnani's recommended en-IN voices
    # fake: no API calls, silence after a delay. For load tests and local dev.
    providers: Literal["real", "fake"] = "real"


settings = TtsSettings()
