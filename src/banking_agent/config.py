from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    groq_Api_key: SecretStr
    groq_model:str = "openai/gpt-oss-120b"


settings = Settings()
