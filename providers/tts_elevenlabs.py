from pathlib import Path
import json
import logging
import os
import tempfile
import subprocess
import base64
from typing import Dict, Any, Optional
from urllib.parse import urlparse, urlunparse

# Attempt to import ElevenLabs client and dependencies
try:
    from elevenlabs.client import ElevenLabs
    import miniaudio
    import numpy as np
    import struct
    logging.getLogger("elevenlabs").setLevel(logging.INFO)
except ImportError as e:
    logging.warning(f"Optional dependency missing (import error): {e}. Will attempt fallback mechanisms if available.")


def generate_audio_sync(text: str, cfg: Dict[str, Any]) -> bytes:
    """
    Generates audio using ElevenLabs.
    
    Args:
        text: The text to synthesize.
        cfg: Configuration dictionary containing 'api_key' and 'voice'.
        
    Returns:
        Raw audio bytes (preferably WAV/PCM).
    """
    elevenlabs_api_key = cfg.get("api_key")
    voice_id = cfg.get("voice", "premade/en_US/Default")
    
    # Validate API Key
    if not elevenlabs_api_key:
        raise ValueError("ELEVENLABS_API_KEY environment variable or config missing.")
        
    client = ElevenLabs(api_key=elevenlabs_api_key)

    try:
        response = client.text_to_speech.convert(
            text=text,
            voice=voice_id,
            model="eleven_multilingual_v2", # Standard high-quality model
            output_format="mp3_44100_128" # Request MP3 to ensure compatibility if WAV generation is flaky, then convert
        )
        
        return response.read()
    except Exception as e:
        logging.error(f"ELEVENLABS API Call Failed: {e}")
        raise

def decode_mp3_bytes(pcm_bytes: bytes) -> bytes:
    """
    Attempts to decode MP3 bytes into raw PCM WAV data (16-bit little-endian).
    
    Args:
        pcm_bytes: Raw byte stream (potentially MP3 encoded).
        
    Returns:
        Bytes representing a standard WAV file header + audio data.
    """
    # Miniaudio is used here to reliably decode MP3 to PCM frames if the input is indeed MP3
    try:
        info, data = miniaudio.decode(mpcm_bytes)
        
        # Ensure we get the raw PCM bytes back in a consistent format (<i2 int16 little endian)
        if hasattr(data, 'tobytes'):
            pcm_bytes = data.tobytes()
        else:
            pcm_bytes = data
            
        return pcm_bytes

    except Exception as e:
        logging.error(f"Failed to decode MP3 using miniaudio: {e}")
        raise RuntimeError(f"Audio decoding failed (miniaudio): {e}")


def process_audio(text: str, cfg: Dict[str, Any]) -> bytes:
    """
    Main entry point for audio generation.
    Attempts to fetch and process the audio from ElevenLabs API.
    """
    try:
        audio_bytes = generate_audio_sync(text, cfg)
        
        # Check file signature to see if it's MP3 or WAV.
        # MP3 usually starts with 'ID3' (0x49 0x44 0x33).
        # WAV usually starts with 'RIFF'.
        if audio_bytes[:4] == b'RIFF':
            return audio_bytes
        
        # If not RIFF, it's likely MP3. Convert to WAV/PCM.
        # Check if we have the decoder (miniaudio)
        try:
            pcm_data = decode_mp3_bytes(audio_bytes)
            return pcm_data
        except RuntimeError:
            # If decoding fails, re-raise or handle as raw bytes depending on strictness.
            # The function signature implies it returns bytes. Returning raw MP3 might break downstream audio players expecting WAV.
            raise RuntimeError("Received MP3 from API but failed to decode to PCM/WAV.")

    except Exception as e:
        print(f"[ELEVENLABS] Failed to process audio: {e}")
        # Re-raise the exception so the caller (main.py) can handle it gracefully or log it.
        raise
