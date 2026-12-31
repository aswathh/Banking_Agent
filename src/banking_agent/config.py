from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    groq_api_key: SecretStr
    groq_model:str = "openai/gpt-oss-120b"
    jwt_secret: SecretStr
    langfuse_public_key: str
    langfuse_secret_key: SecretStr
    langfuse_base_url: str = "https://cloud.langfuse.com"


settings = Settings()
