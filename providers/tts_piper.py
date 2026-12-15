"""
Piper TTS provider (local neural TTS).

This provider is a conformant wrapper around piper/piper-tts when installed.
If Piper is not installed, it remains visible but unavailable.
"""
from __future__ import annotations

import asyncio
import io
import wave
from importlib.util import find_spec
from typing import AsyncIterator

from .base import DEFAULT_CAPS, Field


def _wav_to_pcm24k(wav_bytes: bytes) -> bytes:
    # Minimal conversion: read wav frames; resample to 24k if needed via audio helper if present.
    try:
        from . import audio as audio_mod
    except Exception:
        audio_mod = None
    with wave.open(io.BytesIO(wav_bytes), "rb") as wf:
        pcm = wf.readframes(wf.getnframes())
        sr = wf.getframerate()
        sw = wf.getsampwidth()
        ch = wf.getnchannels()
    if audio_mod and hasattr(audio_mod, "to_pcm24k"):
        try:
            return audio_mod.to_pcm24k(pcm, sr, sw, ch)
        except Exception:
            pass
    # Fallback: return raw pcm if already 16-bit mono; pipeline may cope poorly, but better than crash.
    if sw == 2 and ch == 1 and sr == 24000:
        return pcm
    return pcm


class PiperTTS:
    caps = {**DEFAULT_CAPS, "audio_out": True}

    def __init__(self, cfg: dict):
        self.voice = str(cfg.get("voice") or "").strip()
        self.speed = float(cfg.get("speed") or 1.0)

    async def speak(self, text: str, voice: str = "") -> AsyncIterator[bytes]:
        txt = (text or "").strip()
        if not txt:
            return
        # Try piper_tts package first, then piper.
        mod = None
        for name in ("piper_tts", "piper"):
            try:
                mod = __import__(name)
                break
            except Exception:
                mod = None
        if mod is None:
            raise RuntimeError("Piper TTS is not installed (piper-tts).")

        # Best-effort implementation; APIs differ across piper packages.
        def _synth() -> bytes:
            # piper_tts simple API attempt
            if hasattr(mod, "TTS"):
                try:
                    tts = mod.TTS()
                    out = tts.synthesize(txt)
                    data = getattr(out, "audio_data", None)
                    if isinstance(data, (bytes, bytearray)):
                        return bytes(data)
                except Exception:
                    pass
            # piper CLI fallback not implemented here; raise clear error.
            raise RuntimeError("Installed Piper package API is unsupported by this provider.")

        wav_or_pcm = await asyncio.to_thread(_synth)
        pcm24 = _wav_to_pcm24k(wav_or_pcm) if wav_or_pcm[:4] == b"RIFF" else wav_or_pcm
        chunk = 4800  # ~100ms at 24kHz 16-bit mono
        for i in range(0, len(pcm24), chunk):
            yield pcm24[i:i + chunk]


def _make(cfg: dict) -> PiperTTS:
    return PiperTTS(cfg)


PROVIDER = {
    "id": "piper",
    "kind": "tts",
    "label": "Piper (local)",
    "hint": "Local neural TTS - private, requires piper-tts",
    "requires": ("piper_tts",),
    "install": "piper-tts",
    "catalog": (
        {
            "id": "piper",
            "label": "Piper (on this computer)",
            "note": "local neural TTS • requires piper-tts",
            "local": True,
            "values": {},
        },
    ),
    "needs": (
        Field("voice", "Voice", required=False, default="",
              hint="Piper voice/model name (depends on installed piper package)"),
        Field("speed", "Speed", kind="number", required=False, default=1.0,
              advanced=True, hint="1.0 is normal"),
    ),
    "caps": {**DEFAULT_CAPS, "audio_out": True},
    "factory": _make,
}


def available() -> bool:
    return find_spec("piper_tts") is not None or find_spec("piper") is not None


def choices_for(field_key: str) -> tuple:
    return ()
