"""
Local speech-to-text via faster-whisper or openai-whisper.

WHY THIS EXISTS
    A fully local HEARING option for pipeline mode. Prefers faster-whisper when
    available; falls back to openai-whisper (already common on this machine).

    If neither backend is installed, the provider stays visible in the panel but
    reports as unavailable until installed.
"""
from __future__ import annotations

import asyncio
from importlib.util import find_spec

from .base import DEFAULT_CAPS, Field


def _backend() -> str:
    if find_spec("faster_whisper") is not None:
        return "faster_whisper"
    if find_spec("whisper") is not None:
        return "openai_whisper"
    return ""


class FasterWhisperSTT:
    caps = dict(DEFAULT_CAPS)

    def __init__(self, cfg: dict):
        self.model_name = str(cfg.get("model") or "small")
        self.device = str(cfg.get("device") or "auto")
        self.compute_type = str(cfg.get("compute_type") or "int8")
        self.language = str(cfg.get("language") or "").strip()
        self.detected_language = ""
        self._model = None
        self._backend = ""
        self._lock = asyncio.Lock()

    def _load(self):
        if self._model is not None:
            return self._model, self._backend
        backend = _backend()
        if backend == "faster_whisper":
            from faster_whisper import WhisperModel
            device = self.device
            if device == "auto":
                device = "cpu"
            self._model = WhisperModel(self.model_name, device=device, compute_type=self.compute_type)
            self._backend = backend
            return self._model, self._backend
        if backend == "openai_whisper":
            import whisper
            device = None if self.device == "auto" else self.device
            # openai-whisper handles device internally; load_model supports device arg.
            try:
                self._model = whisper.load_model(self.model_name, device=device) if device else whisper.load_model(self.model_name)
            except Exception:
                self._model = whisper.load_model(self.model_name)
            self._backend = backend
            return self._model, self._backend
        raise RuntimeError(
            "No local Whisper backend installed. Install faster-whisper or openai-whisper."
        )

    async def warmup(self, log=None) -> None:
        """Load the model before the first sentence, not during it."""
        async with self._lock:
            await asyncio.to_thread(self._load)

    async def transcribe(self, pcm: bytes, sample_rate: int = 16000,
                         language: str = "") -> str:
        if not pcm:
            return ""
        async with self._lock:
            model, backend = await asyncio.to_thread(self._load)

        def _run():
            import numpy as np
            audio = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
            lang = (language or self.language or "").strip() or None
            if backend == "faster_whisper":
                segments, info = model.transcribe(
                    audio, language=lang, vad_filter=True,
                    beam_size=1, condition_on_previous_text=False)
                text = " ".join(getattr(s, "text", "").strip() for s in segments).strip()
                return text, getattr(info, "language", "") or ""
            # openai-whisper: greedy decoding is several times faster on CPU
            # and speech-to-text quality for short turns barely differs.
            result = model.transcribe(
                audio, language=lang, fp16=False,
                beam_size=1, temperature=0.0,
                condition_on_previous_text=False,
                without_timestamps=True)
            if isinstance(result, dict):
                return str(result.get("text") or "").strip(), str(result.get("language") or "")
            return str(result or "").strip(), ""

        text, detected = await asyncio.to_thread(_run)
        if detected:
            self.detected_language = str(detected)
        return text


def _make(cfg: dict) -> FasterWhisperSTT:
    return FasterWhisperSTT(cfg)


PROVIDER = {
    "id": "faster_whisper_stt",
    "kind": "stt",
    "label": "Whisper (local)",
    "hint": "Local speech-to-text on this computer - private, no cloud",
    "requires": ("faster_whisper",),  # informational; available() also accepts openai-whisper
    "install": "openai-whisper",
    "catalog": (
        {
            "id": "local",
            "label": "Whisper (local)",
            "note": "on this computer • private • uses openai-whisper/faster-whisper",
            "local": True,
            "values": {"model": "small", "device": "auto", "compute_type": "int8"},
        },
    ),
    "needs": (
        Field("model", "Model", kind="choice",
              choices=("tiny", "base", "small", "medium", "large-v3"),
              default="small",
              hint="Larger models are more accurate but slower"),
        Field("device", "Device", kind="choice",
              choices=("auto", "cpu", "cuda"), default="auto"),
        Field("compute_type", "Compute type", default="int8", required=False,
              advanced=True, hint="Used by faster-whisper; ignored by openai-whisper"),
        Field("language", "Language", required=False, default="",
              hint="Optional: sv, en, etc. Leave empty for auto-detect"),
    ),
    "caps": dict(DEFAULT_CAPS),
    "factory": _make,
}


def available() -> bool:
    return _backend() != ""


def choices_for(field_key: str) -> tuple:
    return ()
