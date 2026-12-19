import os
from typing import Literal
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    LLM_PROVIDER: Literal["openai", "gemini", "ollama", "groq"] = "ollama"
    LLM_MODEL: str = "llama3.2"

    OPENAI_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    GROQ_API_KEY: str = ""
    OLLAMA_BASE_URL: str = "http://localhost:11434"

    DATA_DIR: str = "data"
    OUTPUT_DIR: str = "output"

    # Max documents processed concurrently
    MAX_CONCURRENT_DOCS: int = 2
    # Max retries for failed LLM JSON parsing
    MAX_RETRIES: int = 2
    # Seconds to stagger document start times (avoids API rate limits)
    REQUEST_DELAY_SECONDS: float = 4.0

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
