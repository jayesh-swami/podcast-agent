from typing import Literal

from podcast_agent.common.settings import CommonSettings


class MailerSettings(CommonSettings):
    smtp_user: str = ""
    smtp_password: str = ""  # a Gmail app password
    email_from_name: str = "Daily Briefings"
    app_url: str = "http://localhost:3000"
    # fake: log instead of sending. For load tests: Gmail caps how much one account sends a day.
    providers: Literal["real", "fake"] = "real"


settings = MailerSettings()
