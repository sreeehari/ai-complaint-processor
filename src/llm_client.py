import asyncio
import json
import logging
from abc import ABC, abstractmethod

import httpx

logger = logging.getLogger(__name__)


class BaseLLMClient(ABC):
    @abstractmethod
    async def complete(self, system_prompt: str, user_prompt: str) -> str:
        """Return a free-form text response."""

    @abstractmethod
    async def complete_structured(
        self, system_prompt: str, user_prompt: str
    ) -> dict:
        """Return a parsed JSON dict."""


# ---------------------------------------------------------------------------
# OpenAI
# ---------------------------------------------------------------------------
class OpenAIClient(BaseLLMClient):
    def __init__(self, api_key: str, model: str):
        from openai import AsyncOpenAI  # lazy import – only needed if provider = openai

        self._client = AsyncOpenAI(api_key=api_key)
        self._model = model

    async def complete(self, system_prompt: str, user_prompt: str) -> str:
        response = await self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return response.choices[0].message.content

    async def complete_structured(
        self, system_prompt: str, user_prompt: str
    ) -> dict:
        response = await self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
        )
        return json.loads(response.choices[0].message.content)


# ---------------------------------------------------------------------------
# Google Gemini  (uses REST API via httpx — no SDK dependency)
# ---------------------------------------------------------------------------
class GeminiClient(BaseLLMClient):
    _BASE = "https://generativelanguage.googleapis.com/v1beta/models"

    def __init__(self, api_key: str, model: str):
        self._api_key = api_key
        self._model = model

    @staticmethod
    def _strip_fences(text: str) -> str:
        text = text.strip()
        if text.startswith("```"):
            lines = text.splitlines()
            inner = lines[1:-1] if lines[-1].strip() == "```" else lines[1:]
            text = "\n".join(inner).strip()
        return text

    def _build_body(self, system_prompt: str, user_prompt: str, json_mode: bool = False) -> dict:
        body: dict = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        }
        if json_mode:
            body["generationConfig"] = {"response_mime_type": "application/json"}
        return body

    async def complete(self, system_prompt: str, user_prompt: str) -> str:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self._BASE}/{self._model}:generateContent",
                params={"key": self._api_key},
                json=self._build_body(system_prompt, user_prompt),
            )
            response.raise_for_status()
            return response.json()["candidates"][0]["content"]["parts"][0]["text"]

    async def complete_structured(
        self, system_prompt: str, user_prompt: str
    ) -> dict:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self._BASE}/{self._model}:generateContent",
                params={"key": self._api_key},
                json=self._build_body(system_prompt, user_prompt, json_mode=True),
            )
            response.raise_for_status()
            text = response.json()["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(self._strip_fences(text))


# ---------------------------------------------------------------------------
# Groq  (free tier, OpenAI-compatible REST API, no extra package needed)
# ---------------------------------------------------------------------------
class GroqClient(BaseLLMClient):
    _BASE = "https://api.groq.com/openai/v1/chat/completions"
    _MAX_RETRIES = 4
    _RETRY_BACKOFF = 15  # seconds to wait on 429

    def __init__(self, api_key: str, model: str):
        self._api_key = api_key
        self._model = model
        self._headers = {"Authorization": f"Bearer {api_key}"}

    async def _post(self, payload: dict) -> dict:
        """POST with automatic retry on 429 rate-limit responses."""
        for attempt in range(self._MAX_RETRIES):
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    self._BASE, headers=self._headers, json=payload
                )
            if response.status_code == 429:
                wait = int(response.headers.get("retry-after", self._RETRY_BACKOFF))
                logger.warning(f"Groq rate limit hit — waiting {wait}s (attempt {attempt + 1})")
                await asyncio.sleep(wait)
                continue
            response.raise_for_status()
            return response.json()
        response.raise_for_status()  # raise after all retries exhausted

    async def complete(self, system_prompt: str, user_prompt: str) -> str:
        result = await self._post({
            "model": self._model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        })
        return result["choices"][0]["message"]["content"]

    async def complete_structured(
        self, system_prompt: str, user_prompt: str
    ) -> dict:
        result = await self._post({
            "model": self._model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "response_format": {"type": "json_object"},
        })
        return json.loads(result["choices"][0]["message"]["content"])


# ---------------------------------------------------------------------------
# Ollama (local)
# ---------------------------------------------------------------------------
class OllamaClient(BaseLLMClient):
    def __init__(self, base_url: str, model: str):
        self._base_url = base_url.rstrip("/")
        self._model = model

    async def complete(self, system_prompt: str, user_prompt: str) -> str:
        async with httpx.AsyncClient(timeout=600.0) as client:
            response = await client.post(
                f"{self._base_url}/api/chat",
                json={
                    "model": self._model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "stream": False,
                },
            )
            response.raise_for_status()
            return response.json()["message"]["content"]

    async def complete_structured(
        self, system_prompt: str, user_prompt: str
    ) -> dict:
        async with httpx.AsyncClient(timeout=600.0) as client:
            response = await client.post(
                f"{self._base_url}/api/chat",
                json={
                    "model": self._model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "stream": False,
                    "format": "json",  # Ollama JSON mode — guarantees valid JSON output
                },
            )
            response.raise_for_status()
            return json.loads(response.json()["message"]["content"])


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------
def get_llm_client() -> BaseLLMClient:
    from src.config import settings

    provider = settings.LLM_PROVIDER
    model = settings.LLM_MODEL

    if provider == "openai":
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is not set in .env")
        logger.info(f"Using OpenAI provider, model={model}")
        return OpenAIClient(settings.OPENAI_API_KEY, model)

    elif provider == "gemini":
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is not set in .env")
        logger.info(f"Using Gemini provider, model={model}")
        return GeminiClient(settings.GEMINI_API_KEY, model)

    elif provider == "groq":
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is not set in .env")
        logger.info(f"Using Groq provider, model={model}")
        return GroqClient(settings.GROQ_API_KEY, model)

    elif provider == "ollama":
        logger.info(f"Using Ollama provider, model={model}, url={settings.OLLAMA_BASE_URL}")
        return OllamaClient(settings.OLLAMA_BASE_URL, model)

    raise ValueError(f"Unknown LLM_PROVIDER: '{provider}'. Choose openai | gemini | ollama")
