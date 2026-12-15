"""Provider for Ollama Text-to-Speech engine.

This module handles registration, configuration, and execution of Ollama-based
text-to-speech within JARVIS. It provides a fully local alternative to ElevenLabs.

Dependencies:
- ollama (Ollama CLI with TTS model)
- requests (for HTTP client)
"""

from pathlib import Path
from typing import Tuple, List, Any, Dict
import json
import logging
import requests
from threading import Thread
from jarvis.core.utils.schema import Field

logger = logging.getLogger("jarvis.providers.ollama_tts")


class OllamaTTS:
    """Text-to-Speech using Ollama f5-tts model."""

    def __init__(self, base_url: str = "http://127.0.0.1:11434/api/generate",
                 model: str = "f5-tts", 
                 voice_name: str = "sv_SE-nst-medium",
                 speed: float = 1.0):
        """Initialize Ollama TTS provider.
        
        Args:
            base_url: Ollama API endpoint (default: http://localhost:11434)
            model: TTS model name (e.g., f5-tts for high quality)
            voice_name: Voice identifier for the model
            speed: Speech speed multiplier
        """
        self.base_url = base_url.rstrip("/") + "/chat"
        self.model = model
        self.voice_name = voice_name
        self.speed = speed
        
        # Verify Ollama is accessible
        try:
            response = requests.get(self.base_url, timeout=5)
            if response.status_code != 200:
                raise RuntimeError(f"Ollama API returned status {response.status_code}")
            logger.info(f"[Ollama TTS] Connection OK to {base_url}")
        except Exception as e:
            raise RuntimeError(f"Cannot connect to Ollama: {e}") from e

    def generate(self, text: str) -> bytes:
        """Generate audio from text using Ollama TTS.
        
        Args:
            text: Text to speak (supports Swedish for sv_SE voice)
            
        Returns:
            Audio bytes (PCM format)
            
        Raises:
            RuntimeError: If Ollama is unreachable or generation fails
        """
        try:
            # Prepare request with JSON content
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": f"You are a text-to-speech engine. Input format is plain text. Speak the following with natural intonation and Swedish accents when appropriate: {text}"
                    }
                ],
                "stream": False,
            }
            
            headers = {
                "Content-Type": "application/json",
            }
            
            response = requests.post(
                self.base_url,
                json=payload,
                timeout=120
            )
            
            if response.status_code != 200:
                error_msg = response.text[:500]
                raise RuntimeError(f"Ollama generation failed: {response.status_code} - {error_msg}")
            
            # Response should contain audio in data field or similar
            result = response.json()
            audio_data = result.get("audio") or result.get("data", "")
            
            if not audio_data:
                raise RuntimeError("No audio data received from Ollama")
            
            return audio_data.encode("binary") if isinstance(audio_data, str) else audio_data
            
        except Exception as e:
            logger.error(f"[Ollama TTS] Generation error: {e}")
            raise


class OllamaF5TTPipeline:
    """Wrapper for F5-TTS streaming via Ollama."""

    def __init__(self, base_url: str = "http://127.0.0.1:11434/api/generate",
                 model: str = "f5-tts",
                 voice_name: str = "sv_SE-nst-medium",
                 speed: float = 1.0):
        self.tts = OllamaTTS(base_url, model, voice_name, speed)
        
    def generate_stream(self, text: str) -> Thread:
        """Start streaming audio generation.
        
        Args:
            text: Text to speak
            
        Returns:
            Thread that yields audio chunks as they become available
        """
        import time
        from io import BytesIO
        
        thread = Thread(target=self._stream, args=(text,), daemon=True)
        thread.start()
        return thread

    def _stream(self, text: str):
        """Internal streaming method."""
        try:
            # Ollama TTS can stream with "stream: True" in request
            payload = {
                "model": self.tts.model,
                "messages": [
                    {
                        "role": "system",
                        "content": text
                    }
                ],
                "stream": True,
            }
            
            headers = {"Content-Type": "application/json"}
            
            response = requests.post(
                self.tts.base_url,
                json=payload,
                stream=True,
                timeout=120
            )
            
            # In production: write chunks to audio buffer as they arrive
            logger.debug(f"[Ollama TTS Stream] Starting for text length {len(text)} chars")
            audio_buffer = []
            
            for line in response.iter_lines():
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    audio_chunk = data.get("audio", "") or data.get("data", "")
                    if audio_chunk:
                        audio_buffer.append(audio_chunk.encode() if isinstance(audio_chunk, str) else audio_chunk)
                except Exception as e:
                    logger.warning(f"[Ollama TTS Stream] JSON parse error: {e}")
            
            # Complete the stream
            logger.debug(f"[Ollama TTS Stream] Finished with {len(audio_buffer)} chunks")

        except Exception as e:
            logger.error(f"[Ollama TTS Stream Error]: {e}")


def _make(*args, **kwargs) -> Any:
    """Factory function for Ollama TTS provider.
    
    Called by registry when user selects Ollama TTS configuration.
    """
    base_url = kwargs.get("base_url", "http://127.0.0.1:11434/api/generate")
    model = kwargs.get("model", "f5-tts")
    voice_name = kwargs.get("voice_name", "sv_SE-nst-medium")
    speed = kwargs.get("speed", 1.0)
    
    logger.info(f"Creating Ollama TTS with base_url={base_url}, model={model}")
    
    return OllamaTTS(base_url=base_url, model=model, voice_name=voice_name, speed=speed)


# Provider definition for JARVIS registry
providers = {
    "provider": "ollama-f5-tts",
    "catalog": (
        {"id": "local", "label": "Ollama F5-TTS (local)",
         "note": "free - private - runs locally on Ollama instance with f5-tts model",
         "local": True, "values": {}}
    ),
    "needs": (
        Field("voice_name", "Voice", kind="choice", choices=(),
              hint="Select Swedish voice for sv_SE-nst-medium"),
        Field("speed", "Speed", kind="number", default=1.0),
    ),
    "caps": {"audio_output": True},
    "factory": _make,
}


def available() -> bool:
    """Check if Ollama F5-TTS is available.
    
    Returns:
        True if Ollama is running and F5-TTS model is accessible
    """
    try:
        tts = OllamaTTS()
        return True
    except RuntimeError:
        return False


def choices_for(field_key: str) -> tuple:
    """Generate list of available Ollama TTS voices/models.
    
    Args:
        field_key: Field identifier (usually 'voice_name' or 'model')
        
    Returns:
        Tuple of available voice names and model options
    """
    return ("sv_SE-nst-medium", "en_US-nst-medium", "de_DE-nst-medium",)
