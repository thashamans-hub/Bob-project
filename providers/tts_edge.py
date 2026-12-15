"""Microsoft Edge neural speech synthesis for Swedish."""
from __future__ import annotations

import asyncio
import os
import time
import wave
from importlib.util import find_spec
from pathlib import Path
from typing import AsyncIterator

from . import audio
from .base import DEFAULT_CAPS, Field

DEFAULT_VOICE = "sv-SE-SofieNeural"
VOICES = (
    "sv-SE-SofieNeural",
    "sv-SE-MattiasNeural",
)
_prepared: dict[str, str] = {}


def _data_dir() -> Path:
    root = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    path = root / "MarkAssistant" / "edge-tts"
    path.mkdir(parents=True, exist_ok=True)
    return path


async def _synthesize(text: str, voice: str) -> bytes:
    import edge_tts

    communicator = edge_tts.Communicate(text, voice)
    mp3 = bytearray()
    async for item in communicator.stream():
        if item["type"] == "audio":
            mp3.extend(item["data"])
    if not mp3:
        raise RuntimeError("Microsoft Edge returned no speech audio.")
    return bytes(mp3)


def _decode(data: bytes) -> bytes:
    if find_spec("miniaudio") is None:
        raise RuntimeError("MP3 decoding needs miniaudio; install it with pip install miniaudio.")
    import miniaudio

    decoded = miniaudio.decode(
        data,
        output_format=miniaudio.SampleFormat.SIGNED16,
        nchannels=1,
        sample_rate=audio.SPEAKER_RATE,
    )
    return decoded.samples.tobytes()


class EdgeTTS:
    def __init__(self, cfg: dict):
        self.voice = (cfg.get("voice") or DEFAULT_VOICE).strip()
        if self.voice not in VOICES:
            raise ValueError(f"Unsupported Swedish Edge voice: {self.voice}")
        self.caps = dict(DEFAULT_CAPS)
        self.caps["audio_out"] = True

    async def warmup(self, log=None) -> None:
        if log:
            log("SYS: Edge TTS is online; no model download is needed.")

    async def speak(self, text: str, voice: str = "") -> AsyncIterator[bytes]:
        selected = voice or self.voice
        if selected not in VOICES:
            raise ValueError(f"Unsupported Swedish Edge voice: {selected}")
        for sentence in _split(text):
            mp3 = await _synthesize(sentence, selected)
            pcm = await asyncio.to_thread(_decode, mp3)
            for piece in audio.chunk(pcm):
                yield piece

    def probe(self) -> tuple[bool, str]:
        if not available():
            return False, "Install edge-tts from the provider panel first."
        if self.voice in _prepared:
            return True, _prepared[self.voice]
        sample_path = _data_dir() / f"test-sample-{self.voice}.wav"
        if sample_path.is_file():
            try:
                with wave.open(str(sample_path), "rb") as stream:
                    if stream.getnframes() > 0:
                        return True, f"Sample ready for {self.voice}: {sample_path}"
            except (OSError, wave.Error) as exc:
                return False, f"Stored Edge TTS sample cannot be read: {exc}"
        return False, "Press SAVE to test the selected Swedish voice."


def _split(text: str, max_chars: int = 180) -> list[str]:
    from .tts_system import _split as split
    return split(text, max_chars)


def prepare(values: dict, report=None) -> None:
    values = values or {}
    voice = (values.get("voice") or DEFAULT_VOICE).strip()
    if report:
        report(None, "Testing free online Edge TTS; speech text is sent to Microsoft.")
    if not available():
        if report:
            report(False, "Install edge-tts first; use the INSTALL button.")
        return
    try:
        EdgeTTS({"voice": voice})
        started = time.monotonic()
        mp3 = asyncio.run(_synthesize(
            "Hej! Jag är JARVIS, din lokala assistent.", voice,
        ))
        pcm = _decode(mp3)
        sample_path = _data_dir() / f"test-sample-{voice}.wav"
        with wave.open(str(sample_path), "wb") as stream:
            stream.setnchannels(1)
            stream.setsampwidth(2)
            stream.setframerate(audio.SPEAKER_RATE)
            stream.writeframes(pcm)
        _prepared[voice] = (
            f"{voice} tested; sample saved to {sample_path} "
            f"({time.monotonic() - started:.1f}s)."
        )
        if report:
            report(True, _prepared[voice])
    except Exception as exc:
        _prepared.pop(voice, None)
        if report:
            report(False, f"{type(exc).__name__}: {str(exc)[:180]}")


def _make(cfg: dict) -> EdgeTTS:
    return EdgeTTS(cfg)


PROVIDER = {
    "id": "edge_tts",
    "kind": "tts",
    "label": "Edge TTS Swedish (online, free)",
    "hint": "Free community client for Microsoft's online neural speech; sends text to Microsoft",
    "requires": ("edge_tts",),
    "install": "edge-tts",
    "catalog": (
        {"id": "edge_tts", "label": "Microsoft Edge TTS Swedish",
         "note": "free community client · online · no API key · text is sent to Microsoft",
         "local": False, "values": {}},
    ),
    "needs": (
        Field("voice", "Swedish neural voice", kind="choice", choices=VOICES,
              default=DEFAULT_VOICE, hint="Sofie or Mattias"),
    ),
    "caps": {"audio_out": True},
    "factory": _make,
}


def available() -> bool:
    return find_spec("edge_tts") is not None
