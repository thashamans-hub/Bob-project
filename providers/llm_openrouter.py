"""
Elite OpenRouter and OpenAI compatible LLM provider integration for JARVIS.
Features strict thread safety, robust fallback handling, and quiet background logging.
Fully aligned with project standards and core fallback ladders.
"""
from __future__ import annotations

import asyncio
import json
import logging
import threading
from importlib.util import find_spec
from typing import Any, AsyncIterator, Optional

from .base import DEFAULT_CAPS, Field

logger = logging.getLogger("LLMOpenRouter")

OPENROUTER_API_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "anthropic/claude-3.5-sonnet"

FALLBACK_MODELS = [
    "anthropic/claude-3.5-sonnet",
    "openai/gpt-4o",
    "deepseek/deepseek-chat",
    "meta-llama/llama-3.1-70b-instruct"
]

class OpenRouterLLM:
    """Elite OpenRouter / OpenAI compatible LLM provider with fallback ladder & strict thread safety."""

    def __init__(self, cfg: dict):
        self._lock = threading.Lock()
        self.api_key = (cfg.get("api_key") or "").strip()
        self.base_url = (cfg.get("base_url") or OPENROUTER_API_URL).strip().rstrip("/")
        self.model = (cfg.get("model") or DEFAULT_MODEL).strip()
        self.temperature = _num(cfg.get("temperature"), 0.7)
        self.max_tokens = int(_num(cfg.get("max_tokens"), 4096))
        self.fallback_ladder = cfg.get("fallbacks", FALLBACK_MODELS)
        if not isinstance(self.fallback_ladder, list):
            self.fallback_ladder = FALLBACK_MODELS
        self.caps = dict(DEFAULT_CAPS)
        self.caps["llm"] = True
        self.caps["streaming"] = True

    def _headers(self) -> dict:
        with self._lock:
            return {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://jarvis.local",
                "X-Title": "JARVIS Elite Assistant",
            }

    def _payload(self, messages: list[dict], stream: bool = False, model: Optional[str] = None) -> dict:
        with self._lock:
            return {
                "model": model or self.model,
                "messages": messages,
                "temperature": self.temperature,
                "max_tokens": self.max_tokens,
                "stream": stream,
            }

    async def complete(self, messages: list[dict], model_override: Optional[str] = None) -> str:
        import httpx

        with self._lock:
            models_to_try = [model_override] if model_override else [self.model] + [m for m in self.fallback_ladder if m != self.model]
            headers = self._headers()
            base_url = self.base_url

        last_err = None
        async with httpx.AsyncClient(timeout=60.0) as client:
            for mdl in models_to_try:
                try:
                    url = f"{base_url}/chat/completions"
                    response = await client.post(
                        url,
                        headers=headers,
                        json=self._payload(messages, stream=False, model=mdl)
                    )
                    if response.status_code >= 400:
                        body = response.text
                        logger.debug(f"OpenRouter error status {response.status_code} for model {mdl}: {body}")
                        raise RuntimeError(f"OpenRouter error status {response.status_code}: {body}")
                    
                    data = response.json()
                    choices = data.get("choices", [])
                    if not choices:
                        raise RuntimeError("OpenRouter returned no choices.")
                    
                    content = choices[0].get("message", {}).get("content", "")
                    return content
                except Exception as e:
                    last_err = e
                    logger.debug(f"OpenRouter model {mdl} failed: {e}. Trying next in ladder.")
                    continue
            
            logger.error(f"All OpenRouter models failed. Last error: {last_err}")
            raise RuntimeError(f"All OpenRouter models failed. Last error: {last_err}")

    async def stream(self, messages: list[dict], model_override: Optional[str] = None) -> AsyncIterator[str]:
        import httpx

        with self._lock:
            models_to_try = [model_override] if model_override else [self.model] + [m for m in self.fallback_ladder if m != self.model]
            headers = self._headers()
            base_url = self.base_url

        last_err = None
        async with httpx.AsyncClient(timeout=60.0) as client:
            for mdl in models_to_try:
                try:
                    url = f"{base_url}/chat/completions"
                    async with client.stream(
                        "POST",
                        url,
                        headers=headers,
                        json=self._payload(messages, stream=True, model=mdl)
                    ) as response:
                        if response.status_code >= 400:
                            body = await response.aread()
                            body_str = body.decode('utf-8', 'replace')
                            logger.debug(f"OpenRouter streaming error {response.status_code} for model {mdl}: {body_str}")
                            raise RuntimeError(f"OpenRouter streaming error {response.status_code}: {body_str}")
                        
                        async for line in response.aiter_lines():
                            if not line.startswith("data: "):
                                continue
                            data_str = line[6:].strip()
                            if data_str == "[DONE]":
                                break
                            try:
                                obj = json.loads(data_str)
                                delta = obj.get("choices", [{}])[0].get("delta", {}).get("content", "")
                                if delta:
                                    yield delta
                            except Exception:
                                pass
                        return
                except Exception as e:
                    last_err = e
                    logger.debug(f"OpenRouter streaming model {mdl} failed: {e}. Trying next in ladder.")
                    continue
            
            logger.error(f"All OpenRouter streaming models failed. Last error: {last_err}")
            raise RuntimeError(f"All OpenRouter streaming models failed. Last error: {last_err}")

    def probe(self) -> tuple[bool, str]:
        with self._lock:
            if not self.api_key:
                return False, "No OpenRouter API key configured."
            return True, f"OpenRouter elite provider ready with model {self.model}."


def _num(value, default: float) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _make(cfg: dict) -> OpenRouterLLM:
    return OpenRouterLLM(cfg)


PROVIDER = {
    "id": "openrouter",
    "kind": "llm",
    "label": "OpenRouter Elite LLM",
    "hint": "Access elite cloud models (Claude 3.5 Sonnet, GPT-4o, DeepSeek) with automatic fallbacks and streaming",
    "requires": ("httpx",),
    "catalog": (
        {"id": "openrouter", "label": "OpenRouter Elite",
         "note": "cloud · multi-model fallback ladder · streaming · cost optimized", "local": False,
         "values": {}},
    ),
    "needs": (
        Field("api_key", "OpenRouter API Key", kind="secret",
              hint="openrouter.ai -> Keys"),
        Field("model", "Primary Model", kind="choice", choices=FALLBACK_MODELS,
              default=DEFAULT_MODEL, required=False,
              hint="Primary elite model to use"),
        Field("temperature", "Temperature", kind="number", default=0.7,
              required=False, advanced=True, hint="0.0 to 2.0"),
        Field("max_tokens", "Max Tokens", kind="number", default=4096,
              required=False, advanced=True, hint="Maximum response length"),
    ),
    "caps": {"llm": True, "streaming": True},
    "factory": _make,
}


def available() -> bool:
    return find_spec("httpx") is not None
