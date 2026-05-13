from pydantic_settings import BaseSettings
import json


class Settings(BaseSettings):
    ANTHROPIC_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    LLM_PROVIDER: str = "gemini"  # options: anthropic, openai, gemini, mock
    MOCK_FALLBACK: bool = True
    APP_ENV: str = "development"
    CORS_ORIGINS: str = '["http://localhost:5173", "http://localhost:4173"]'

    @property
    def cors_list(self) -> list[str]:
        return json.loads(self.CORS_ORIGINS)

    model_config = {"env_file": ".env"}


settings = Settings()
