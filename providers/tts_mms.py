"""Local Swedish Meta MMS-TTS synthesis."""
from __future__ import annotations

import asyncio
import os
import threading
import time
import wave
from importlib.util import find_spec
from pathlib import Path
from typing import AsyncIterator

from . import audio
from .base import DEFAULT_CAPS, Field

MODEL_ID = "facebook/mms-tts-swe"
_model = None
_tokenizer = None
_model_lock = threading.Lock()
_prepared = ""


def _data_dir() -> Path:
    root = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    path = root / "MarkAssistant" / "mms-tts-swe"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _load(cfg: dict | None = None):
    global _model, _tokenizer
    with _model_lock:
        if _model is not None and _tokenizer is not None:
            return _model, _tokenizer
        from transformers import AutoTokenizer, VitsModel

        cache = _data_dir() / "hf-cache"
        _tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, cache_dir=str(cache))
        _model = VitsModel.from_pretrained(MODEL_ID, cache_dir=str(cache)).eval()
        return _model, _tokenizer


def _synthesize(model, tokenizer, text: str) -> tuple[bytes, int]:
    import torch

    inputs = tokenizer(text, return_tensors="pt")
    with torch.inference_mode():
        samples = model(**inputs).waveform.squeeze(0).cpu().numpy()
    return audio.to_pcm16(samples), int(model.config.sampling_rate)


class MMSTTS:
    def __init__(self, cfg: dict):
        self.cfg = dict(cfg)
        self.caps = dict(DEFAULT_CAPS)
        self.caps["audio_out"] = True
        self._log = cfg.get("log") or (lambda _message: None)

    async def warmup(self, log=None) -> None:
        if log:
            self._log = log
        try:
            started = time.monotonic()
            await asyncio.to_thread(_load, self.cfg)
            self._log(
                f"SYS: Swedish MMS-TTS ready in {time.monotonic() - started:.1f}s"
            )
        except Exception as exc:
            self._log(f"SYS: MMS-TTS not ready - {type(exc).__name__}: {str(exc)[:160]}")

    async def speak(self, text: str, voice: str = "") -> AsyncIterator[bytes]:
        del voice
        model, tokenizer = await asyncio.to_thread(_load, self.cfg)
        for sentence in _split(text):
            pcm, rate = await asyncio.to_thread(
                _synthesize, model, tokenizer, sentence,
            )
            for piece in audio.chunk(audio.resample(pcm, rate, audio.SPEAKER_RATE)):
                yield piece

    def probe(self) -> tuple[bool, str]:
        if not available():
            return False, "Install the Transformers PyTorch runtime first."
        if _prepared:
            return True, _prepared
        sample_path = _data_dir() / "test-sample.wav"
        if sample_path.is_file():
            try:
                with wave.open(str(sample_path), "rb") as stream:
                    if stream.getnframes() > 0 and stream.getframerate() > 0:
                        return True, f"MMS-TTS sample is ready at {sample_path}."
            except (OSError, wave.Error) as exc:
                return False, f"Stored MMS-TTS sample cannot be read: {exc}"
        if _model is None:
            return False, "MMS-TTS is not prepared yet. Save settings to download and test it."
        return True, "MMS-TTS model is loaded and ready."


def _split(text: str, max_chars: int = 180) -> list[str]:
    from .tts_system import _split as split
    return split(text, max_chars)


def prepare(values: dict, report=None) -> None:
    global _prepared
    if report:
        report(None, "Preparing local Swedish MMS-TTS; first model download is about 145 MB.")
    if not available():
        if report:
            report(False, "Install transformers[torch] first; use the INSTALL button.")
        return
    try:
        started = time.monotonic()
        model, tokenizer = _load(values or {})
        pcm, rate = _synthesize(
            model, tokenizer,
            "Hej! Jag är JARVIS, din lokala assistent.",
        )
        sample_path = _data_dir() / "test-sample.wav"
        with wave.open(str(sample_path), "wb") as stream:
            stream.setnchannels(1)
            stream.setsampwidth(2)
            stream.setframerate(rate)
            stream.writeframes(pcm)
        _prepared = (
            f"MMS-TTS tested; sample saved to {sample_path} "
            f"({time.monotonic() - started:.1f}s)."
        )
        if report:
            report(True, _prepared)
    except Exception as exc:
        _prepared = ""
        if report:
            report(False, f"{type(exc).__name__}: {str(exc)[:180]}")


def _make(cfg: dict) -> MMSTTS:
    return MMSTTS(cfg)


PROVIDER = {
    "id": "mms_tts",
    "kind": "tts",
    "label": "MMS-TTS Swedish (local)",
    "hint": "Swedish neural voice synthesis, runs on this computer",
    "requires": ("torch", "transformers"),
    "install": "transformers[torch]",
    "catalog": (
        {"id": "mms_tts", "label": "MMS-TTS Swedish (on this computer)",
         "note": "free for non-commercial use - private - about 145 MB",
         "local": True, "values": {}},
    ),
    "needs": (
        Field("model", "Swedish voice model", kind="choice",
              choices=(MODEL_ID,), default=MODEL_ID, required=False,
              hint="Meta MMS-TTS Swedish"),
    ),
    "caps": {"audio_out": True},
    "factory": _make,
}


def available() -> bool:
    return find_spec("torch") is not None and find_spec("transformers") is not None
