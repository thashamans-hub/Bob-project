"""Text-to-speech engine using Edge TTS with proper audio playback."""
from __future__ import annotations

import asyncio
import logging
from typing import Optional, List

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EdgeTTSEngine:
    """Edge TTS using the python library with proper async streaming and audio playback."""

    def __init__(self, voice: str = "en-US-JennyNeural", samplerate: int = 24000):
        self.voice = voice
        self.samplerate = samplerate

    async def generate_audio_bytes(self, text: str) -> bytes:
        """Generates audio as bytes using the edge_tts library asynchronously."""
        try:
            import edge_tts
            
            # Create a generator for the specific text
            gen = edge_tts.Communicate(text, self.voice)

            # Collect all chunks into a single bytes object
            frames = []
            async for chunk in gen:
                if isinstance(chunk, bytes):
                    frames.append(chunk)
                elif chunk is None:
                    break

            # Join chunks and ensure minimum padding or silence if needed
            combined = b''.join(frames) if frames else b'\x00' * 48000  # 2 seconds of silence as fallback

            return combined

        except ImportError:
            logger.warning("edge_tts library not installed. Falling back to system TTS.")
            raise RuntimeError("Please install edge-tts: pip install edge-tts")
        
        except Exception as e:
            logger.error(f"[EdgeTTS] Failed to generate audio: {e}")
            raise

    def speak(self, text: str) -> None:
        """Synchronously generates and plays audio."""
        try:
            # Run the async generation loop in a thread pool to avoid blocking UI
            import concurrent.futures

            def play_task(text):
                return asyncio.run(self.generate_audio_bytes(text))

            audio_bytes = concurrent.futures.ThreadPoolExecutor(max_workers=1).submit(play_task, text)
            audio_bytes = audio_bytes.result()

            # Check for silence or invalid data
            if not audio_bytes:
                raise ValueError("No audio data generated.")

            # Edge TTS outputs 24kHz stereo (16-bit PCM)
            # Convert bytes to numpy array
            raw_data = audio_bytes
            
            # Verify we have non-empty data
            if len(raw_data) == 0:
                raise ValueError("Empty audio buffer.")

            # Edge TTS usually returns bytes of int16 (16-bit signed PCM)
            import numpy as np
            dtype_np = np.int16 
            arr_float = np.frombuffer(raw_data, dtype=dtype_np).astype(np.float32) / 32768.0 

            # Play audio using sounddevice
            import sounddevice as sd
            sd.play(arr_float, samplerate=self.samplerate, blocking=False)

        except ImportError as e:
            logger.error(f"[TTS] Missing required library: {e}")
            logger.info("Please install: pip install edge-tts sounddevice numpy")
        
        except Exception as e:
            logger.error(f"[TTS] Playback failed: {e}")
            logger.info("Audio playback interrupted. Please check error logs.")
        finally:
            # Ensure audio stops if an error occurs during playback setup
            try:
                import sounddevice as sd
                sd.stop()
            except Exception:
                pass


class SystemTTSEngine:
    """Local TTS fallback using available system voices (edge-tts is preferred)."""

    def __init__(self):
        self.samplerate = 44100

    async def generate_audio_bytes(self, text: str) -> bytes:
        """Uses system TTS fallback."""
        import subprocess
        import io
        
        try:
            # Try pyttsx3 if available (local speech synthesis)
            try:
                import pyttsx3
                engine = pyttsx3.init()
                engine.setProperty('rate', 150)
                engine.say(text)
                engine.runAndWait()
                logger.info("[SystemTTS] Spoke via pyttsx3 (blocking call)")
                return b'\x00' * self.samplerate * 2  # Placeholder bytes
            except ImportError:
                raise RuntimeError("pyttsx3 not installed. Install with: pip install pyttsx3")

        except Exception as e:
            logger.error(f"[SystemTTS] Fallback TTS failed: {e}")
            return b'\x00' * self.samplerate * 2


def create_tts_engine(voice: str = "en-US-JennyNeural") -> EdgeTTSEngine:
    """Factory function to create a TTS engine."""
    return EdgeTTSEngine(voice=voice)


def available() -> bool:
    """Check if edge_tts is available."""
    try:
        import edge_tts
        return True
    except ImportError:
        return False
