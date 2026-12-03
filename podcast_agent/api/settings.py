from podcast_agent.common.settings import CommonSettings


class ApiSettings(CommonSettings):
    jwt_secret: str
    jwt_expiry_days: int = 7
    # Browsers only send Secure cookies over https: true when deployed, false on localhost.
    cookie_secure: bool = False


settings = ApiSettings()
