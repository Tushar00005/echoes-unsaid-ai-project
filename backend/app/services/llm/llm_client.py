"""
Thin, provider-agnostic client for the LLM reasoning layer.

Design intent: the rest of the pipeline (hypothesis_generator.py) should never
know or care which provider is configured. If no API key is configured
(LLM_PROVIDER=none, or LLM_API_KEY empty), calls raise LLMUnavailable and the
caller falls back to the deterministic heuristic hypothesis generator, so the
whole application still runs end-to-end without external network access.
"""
import json
from typing import Optional

import httpx

from app.core.config import get_settings

settings = get_settings()


class LLMUnavailable(Exception):
    pass


class LLMClient:
    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self.api_key = settings.LLM_API_KEY
        self.model = settings.LLM_MODEL

    @property
    def enabled(self) -> bool:
        return self.provider in ("anthropic", "openai") and bool(self.api_key)

    async def complete_json(self, system_prompt: str, user_prompt: str) -> dict:
        """Calls the configured LLM and expects a raw JSON object back."""
        if not self.enabled:
            raise LLMUnavailable("No LLM provider configured; using heuristic fallback.")

        if self.provider == "anthropic":
            return await self._call_anthropic(system_prompt, user_prompt)
        if self.provider == "openai":
            return await self._call_openai(system_prompt, user_prompt)
        raise LLMUnavailable(f"Unknown provider: {self.provider}")

    async def _call_anthropic(self, system_prompt: str, user_prompt: str) -> dict:
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": self.api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": self.model,
                    "max_tokens": 1500,
                    "system": system_prompt,
                    "messages": [{"role": "user", "content": user_prompt}],
                },
            )
            resp.raise_for_status()
            data = resp.json()
            text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
            return self._safe_json(text)

    async def _call_openai(self, system_prompt: str, user_prompt: str) -> dict:
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}", "content-type": "application/json"},
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "response_format": {"type": "json_object"},
                },
            )
            resp.raise_for_status()
            data = resp.json()
            text = data["choices"][0]["message"]["content"]
            return self._safe_json(text)

    @staticmethod
    def _safe_json(text: str) -> dict:
        cleaned = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise LLMUnavailable(f"LLM returned non-JSON output: {exc}") from exc
