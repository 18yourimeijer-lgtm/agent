from __future__ import annotations

import json
import re
import time
from typing import Any

import httpx

from app.config import settings


class LLMError(RuntimeError):
    pass


class LLMClient:
    """Client voor een OpenAI-compatibel chat-completions endpoint.

    Werkt met OpenAI, Azure OpenAI (gateway), Mistral, Ollama, vLLM,
    OpenRouter en elke andere provider die `/chat/completions` aanbiedt.
    De provider is volledig instelbaar via omgevingsvariabelen.
    """

    def __init__(self) -> None:
        self.base_url = settings.llm_api_base_url.rstrip("/")
        self.api_key = settings.llm_api_key
        self.model = settings.llm_model
        self.temperature = settings.llm_temperature
        self.max_tokens = settings.llm_max_tokens
        self.timeout = settings.llm_timeout

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key) and bool(self.model)

    def chat(self, system: str, user: str, json_mode: bool = True, retries: int = 2) -> str:
        if not self.is_configured:
            raise LLMError(
                "LLM is niet geconfigureerd. Stel LLM_API_KEY en LLM_MODEL in (.env)."
            )

        headers = {"Authorization": f"Bearer {self.api_key}"}
        payload = {
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        last_error: Exception | None = None
        for attempt in range(retries + 1):
            try:
                with httpx.Client(timeout=self.timeout) as client:
                    resp = client.post(
                        f"{self.base_url}/chat/completions", headers=headers, json=payload
                    )
                if resp.status_code in (429, 500, 502, 503, 504):
                    last_error = LLMError(f"LLM endpoint gaf HTTP {resp.status_code}: {resp.text[:300]}")
                    time.sleep(2**attempt)
                    continue
                resp.raise_for_status()
                data = resp.json()
                return data["choices"][0]["message"]["content"] or ""
            except (httpx.HTTPError, KeyError, ValueError) as exc:
                last_error = exc
                time.sleep(2**attempt)
        raise LLMError(f"LLM-aanroep mislukt na {retries + 1} pogingen: {last_error}")

    def chat_json(self, system: str, user: str) -> dict[str, Any]:
        raw = self.chat(system, user, json_mode=True)
        parsed = _extract_json(raw)
        if parsed is None:
            raise LLMError("LLM gaf geen geldige JSON terug.")
        return parsed


def _extract_json(raw: str) -> dict[str, Any] | None:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        data = json.loads(text)
        return data if isinstance(data, dict) else None
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            data = json.loads(match.group(0))
            return data if isinstance(data, dict) else None
        except json.JSONDecodeError:
            return None
    return None


llm_client = LLMClient()
