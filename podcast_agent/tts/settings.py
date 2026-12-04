from podcast_agent.common.settings import CommonSettings


class TtsSettings(CommonSettings):
    gnani_api_key: str = ""
    tts_voice: str = "Sunaina"  # one of Gnani's recommended en-IN voices


settings = TtsSettings()
