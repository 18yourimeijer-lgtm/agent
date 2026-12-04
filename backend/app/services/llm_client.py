from __future__ import annotations

import json
import re
import threading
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
    De provider is instelbaar via omgevingsvariabelen óf via de app-settings
    (ingesteld in de UI), die voorrang krijgen.
    """

    def __init__(self) -> None:
        self.base_url = settings.llm_api_base_url.rstrip("/")
        self.api_key = settings.llm_api_key
        self.model = settings.llm_model
        self.temperature = settings.llm_temperature
        self.max_tokens = settings.llm_max_tokens
        self.timeout = settings.llm_timeout
        self._lock = threading.Lock()
        self._overrides: dict[str, str] = {}

    def configure(self, api_key: str | None = None, base_url: str | None = None,
                  model: str | None = None) -> None:
        with self._lock:
            if api_key:
                self._overrides["api_key"] = api_key
            if base_url:
                self._overrides["base_url"] = base_url.rstrip("/")
            if model:
                self._overrides["model"] = model

    def clear_overrides(self) -> None:
        with self._lock:
            self._overrides.clear()

    @property
    def effective_api_key(self) -> str:
        return self._overrides.get("api_key") or self.api_key

    @property
    def effective_base_url(self) -> str:
        return self._overrides.get("base_url") or self.base_url

    @property
    def effective_model(self) -> str:
        return self._overrides.get("model") or self.model

    @property
    def is_configured(self) -> bool:
        return bool(self.effective_api_key) and bool(self.effective_model)

    def chat(self, system: str, user: str, json_mode: bool = True, retries: int = 2) -> str:
        if not self.is_configured:
            raise LLMError(
                "LLM is niet geconfigureerd. Vul een API-sleutel in via de instellingen "
                "(tandwiel in de zijbalk) of stel LLM_API_KEY in op de server."
            )

        headers = {"Authorization": f"Bearer {self.effective_api_key}"}
        payload = {
            "model": self.effective_model,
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
                        f"{self.effective_base_url}/chat/completions", headers=headers, json=payload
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
