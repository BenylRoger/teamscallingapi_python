from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # AzureAd section
    AZURE_TENANT_ID: str = ""
    AZURE_CLIENT_ID: str = ""
    AZURE_CLIENT_SECRET: str = ""

    # Graph section
    BOT_ID: str = ""
    CALLBACK_URL: str = ""
    TARGET_USER_ID: str = ""
    INCOMING_CALL_BEHAVIOR: str = "answer"  # "answer" or "reject"
    AUDIO_PROMPT_URL: str = ""
    AUDIO_WAIT_SECONDS: int = 10

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
