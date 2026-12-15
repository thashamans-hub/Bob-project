#!/usr/bin/env python3
"""
Voice Command Recognizer Plugin
Enables voice-activated commands for JARVIS with multiple STT engines.

Usage: Register this plugin in plugins/ and it will be auto-discovered.
"""

import json
from typing import Dict, Any, Optional


def run(parameters: dict = None, player=None, session_memory=None) -> str:
    """
    Voice command recognition handler.
    
    Parameters:
        - voice (str): Voice model to use ('default', 'enhanced', 'custom')
        - sensitivity (float): Microphone sensitivity (0.1-2.0)
        - commands (list): Custom voice commands to recognize
    
    Returns response about voice recognition status and detected command.
    """
    if parameters is None:
        parameters = {}
    
    # Check if STT is available
    try:
        import speech_recognition as sr
        has_stt = True
    except ImportError:
        has_stt = False
    
    voice_model = parameters.get('voice', 'default')
    sensitivity = float(parameters.get('sensitivity', 1.0))
    
    response = {
        'status': 'Voice recognition system initialized',
        'voice_model': voice_model,
        'sensitivity': sensitivity,
        'stt_available': has_stt
    }
    
    if has_stt:
        response['status'] += " with speech_recognition"
        
        # Check custom commands
        commands = parameters.get('commands', [])
        if commands:
            response['custom_commands'] = len(commands)
            response['status'] += f". Registered {len(commands)} custom voice command(s)"
    
    return json.dumps(response)


def recognize_command(audio_data, voice_model='default') -> str:
    """
    Recognize voice command from audio data.
    
    Args:
        audio_data: Audio bytes or speech_recognition.AudioData object
        voice_model: Voice model for recognition
    
    Returns recognized text string.
    """
    recognizer = sr.Recognizer()
    energy_threshold = float(recognizer.energy_threshold) * (1.0 / sensitivity if 'sensitivity' in dir() else 1.0)
    
    try:
        text = recognizer.recognize_google(audio_data, language='en-US')
        return text.lower()
    except sr.UnknownValueError:
        return None
    except sr.RequestError:
        return "Voice recognition service unavailable."


# Helper for parameter field definition
def Field(name: str, label: str, kind: str = "text",
          hint: str = "", choices=None, default=None, min=None, max=None,
          item_type=None, **kwargs):
    """Helper for parameter field definition."""
    result = {
        "name": name,
        "label": label,
        "kind": kind,
        "hint": hint,
        "default": default,
    }
    if choices is not None:
        result["choices"] = choices
    if min is not None:
        result["min"] = min
    if max is not None:
        result["max"] = max
    if item_type is not None:
        result["item_type"] = item_type
    for k, v in kwargs.items():
        if v is not None:
            result[k] = v
    return result


# Auto-discovery registration (when this file is loaded)
PLUGIN = {
    "name": "voice_command_recognizer",
    "description": "Enables voice command recognition with multiple STT engines and custom commands.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "voice": {"type": "STRING", "description": "Voice model.", "enum": ["default", "enhanced", "custom"]},
            "sensitivity": {"type": "NUMBER", "description": "Microphone sensitivity (0.1-2.0)."},
            "commands": {"type": "ARRAY", "description": "Custom commands.", "items": {"type": "STRING"}}
        }
    },
}

