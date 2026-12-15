import os
from typing import AsyncGenerator, Optional, Dict, Any, TYPE_CHECKING
from aiohttp import ClientSession, TCPConnector, ClientTimeout
from pathlib import Path

if TYPE_CHECKING:
    from main import TTSProviderConfig


class OpenRouterTTSProvider:
    MODELS = {
        "default": "mistral-medium@latest", 
        "custom": lambda config: getattr(config, 'model_name', 'mistral-small@2402') or None
    }

    def __init__(self, config: "TTSProviderConfig"):
        self.config = config
        self.api_key = config.get("api_key")
        if not self.api_key:
            # Try to load from environment variable
            self.api_key = os.getenv("OPENROUTER_API_KEY", "")
            if not self.api_key:
                raise ValueError("OpenRouter API key not configured. Please set OPENROUTER_API_KEY or provide it in config.")
        
        self.base_url = getattr(config, "base_url", "https://openrouter.ai/api/v1")
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": os.getenv("JARVIS_APP_URL", "https://example.com"), # Dummy referer for OpenRouter compliance
            "X-Title": "Jarvis AI" 
        }

    async def generate(
        self,
        text: str,
        voice_id: Optional[str] = None,
        speed: float = 1.0,
        response_format: str = "mp3"
    ) -> AsyncGenerator[bytes, None]:
        """
        Streams audio data from OpenRouter for the specified model.
        
        Args:
            text: The text to synthesize.
            voice_id: Specific voice/model identifier if not handled by prompt.
            speed: Speaking rate (default 1.0).
            response_format: Output format (mp3 is standard).
            
        Yields:
            Chunks of binary audio data.
        """
        # Validate model existence via OpenRouter's schema or try-catch strategy
        if not voice_id and hasattr(self.config, 'model_name'):
            voice_id = self.config.model_name
            
        if not voice_id:
            # Default fallback if no model specified
            voice_id = "mistral-small@2402" 

        payload = {
            "model": voice_id,
            "input": text,
            "options": {
                "voice": voice_id,
                "speed": speed,
                "format": response_format
            }
        }

        timeout = ClientTimeout(total=120)  # Increase timeout for audio generation
        
        # OpenRouter expects either 'input' as string (chat) or list of messages. 
        # For TTS voice models, 'input' is typically the text string to speak directly.
        
        try:
            async with ClientSession() as session:
                url = f"{self.base_url}/chat/completions"
                connector = TCPConnector(limit=1)  # Single connection reuse
                
                async with session.post(url, json=payload, headers=self.headers, timeout=timeout) as response:
                    if response.status != 200:
                        error_text = await response.text()
                        print(f"[ERROR] OpenRouter TTS Failed for model {voice_id}:")
                        print(f"Status: {response.status}")
                        print(f"Error Body: {error_text}")
                        raise ValueError(f"TTS Generation failed: {response.status} - {error_text}")
                    
                    async for chunk in response.content.iter_chunks():
                        if chunk[0]:  # Check for actual data bytes
                            yield chunk[0]

        except Exception as e:
            print(f"[ERROR] Unexpected error during TTS streaming: {e}")
            raise
