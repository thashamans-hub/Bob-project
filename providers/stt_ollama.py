"""
Speech-to-text through an Ollama/OpenAI-compatible audio transcription endpoint.

WHY THIS EXISTS
    HEARING in the pipeline needs an STT provider. Ollama is a common local
    choice; this provider talks to an OpenAI-compatible /v1/audio/transcriptions
    endpoint so it can work with Ollama or any compatible local server.

    The endpoint must accept multipart/form-data with a file field and return
    JSON containing "text" (OpenAI-compatible shape). If your Ollama build/model
    does not expose audio transcription, use a local Whisper server instead.

NO HEAVY IMPORTS AT MODULE SCOPE
    httpx is already present in the Bob environment; we still import it lazily in
    factory/transcribe paths to keep discovery cheap and robust.
"""
from __future__ import annotations

import io
import wave
from importlib.util import find_spec
from typing import Optional

from .base import DEFAULT_CAPS, Field


def _pcm_to_wav(pcm: bytes, sample_rate: int = 16000) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(int(sample_rate or 16000))
        wf.writeframes(pcm)
    return buf.getvalue()


class OllamaSTT:
    caps = dict(DEFAULT_CAPS)

    def __init__(self, cfg: dict):
        self.base_url = str(cfg.get("base_url") or "http://127.0.0.1:11434/v1").rstrip("/")
        self.model = str(cfg.get("model") or "whisper")
        self.api_key = str(cfg.get("api_key") or "").strip()
        self.language = str(cfg.get("language") or "").strip()
        self.detected_language = ""

    async def transcribe(self, pcm: bytes, sample_rate: int = 16000,
                         language: str = "") -> str:
        if not pcm:
            return ""
        try:
            import httpx
        except Exception as e:
            raise RuntimeError(f"httpx not available for STT: {e}") from e

        url = self.base_url + "/audio/transcriptions"
        wav = _pcm_to_wav(pcm, sample_rate=sample_rate)
        data = {"model": self.model}
        lang = (language or self.language or "").strip()
        if lang:
            data["language"] = lang
        headers = {}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                url,
                headers=headers,
                data=data,
                files={"file": ("audio.wav", wav, "audio/wav")},
            )
            resp.raise_for_status()
            try:
                payload = resp.json()
            except Exception:
                text = resp.text.strip()
                return text
        if isinstance(payload, dict):
            if payload.get("language"):
                self.detected_language = str(payload.get("language"))
            text = payload.get("text")
            if isinstance(text, str):
                return text.strip()
            # Some servers may return {segments:[{text:...}]}
            segs = payload.get("segments")
            if isinstance(segs, list):
                parts = []
                for s in segs:
                    if isinstance(s, dict) and isinstance(s.get("text"), str):
                        parts.append(s["text"])
                return " ".join(parts).strip()
        if isinstance(payload, str):
            return payload.strip()
        return ""


def _make(cfg: dict) -> OllamaSTT:
    return OllamaSTT(cfg)


PROVIDER = {
    "id": "ollama_stt",
    "kind": "stt",
    "label": "Ollama / Local Whisper endpoint",
    "hint": "Local OpenAI-compatible audio transcription (Ollama or Whisper server)",
    "requires": ("httpx",),
    "install": "httpx",
    "catalog": (
        {
            "id": "ollama",
            "label": "Ollama (local)",
            "note": "on this computer • OpenAI-compatible /v1/audio/transcriptions",
            "local": True,
            "values": {
                "base_url": "http://127.0.0.1:11434/v1",
                "model": "whisper",
            },
        },
        {
            "id": "local_whisper",
            "label": "Local Whisper server",
            "note": "on this computer • OpenAI-compatible transcription endpoint",
            "local": True,
            "values": {
                "base_url": "http://127.0.0.1:8000/v1",
                "model": "whisper-1",
            },
        },
    ),
    "needs": (
        Field("base_url", "Base URL", default="http://127.0.0.1:11434/v1",
              hint="OpenAI-compatible base URL, e.g. http://127.0.0.1:11434/v1"),
        Field("model", "Model", default="whisper",
              hint="Transcription model name exposed by the endpoint"),
        Field("api_key", "API key", kind="secret", required=False, default="",
              hint="Usually empty for local servers"),
        Field("language", "Language", required=False, default="",
              hint="Optional: sv, en, etc. Leave empty for auto-detect"),
    ),
    "caps": dict(DEFAULT_CAPS),
    "factory": _make,
}


def available() -> bool:
    return find_spec("httpx") is not None


def choices_for(field_key: str) -> tuple:
    return ()
