"""Unified LLM client for Ollama and OpenRouter providers."""
from __future__ import annotations

import json
import time
import logging
from typing import AsyncGenerator, Dict, Any, List, Optional, Generator
import requests

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LLMClient:
    """
    A unified client for interacting with Ollama and OpenRouter LLM APIs.
    Supports streaming responses, tool calling, and automatic fallback ladders.
    """

    def __init__(self, base_url: str = "http://127.0.0.1:11434", provider: str = "ollama"):
        """
        Initialize the LLMClient.

        Args:
            base_url (str): The base URL for the Ollama API or OpenRouter API.
            provider (str): Either "ollama" or "openrouter".
        """
        self.base_url = base_url.rstrip('/')
        self.provider = provider.lower()
        self.session = requests.Session()
        self._ensure_connection()

    def _get_api_key(self) -> Optional[str]:
        """Fetch OpenRouter API key from config if using OpenRouter provider."""
        try:
            from memory.config_manager import get_llm_api_key
            return get_llm_api_key("openrouter") or ""
        except Exception:
            return None

    def _ensure_connection(self) -> None:
        """Ensures that a connection to the LLM server can be established."""
        try:
            if self.provider == "ollama":
                response = self.session.get(
                    f"{self.base_url}/api/tags", timeout=5
                )
                if response.status_code != 200:
                    logger.warning(f"Ollama connection check failed with status {response.status_code}")
            elif self.provider == "openrouter":
                api_key = self._get_api_key()
                if api_key:
                    headers = {
                        "Authorization": f"Bearer {api_key}",
                        "HTTP-Referer": "https://jarvis.local",
                    }
                    response = self.session.get(
                        f"{self.base_url}/v1/models", timeout=10, headers=headers
                    )
                    if response.status_code != 200:
                        logger.warning(f"OpenRouter connection check failed with status {response.status_code}")
        except requests.exceptions.ConnectionError as e:
            error_msg = f"[LLM] Initial connection failed: {e}"
            logger.error(error_msg)
            if self.provider == "ollama":
                if "Connection refused" in str(e) or "timed out" in str(e):
                    raise RuntimeError(
                        "Ollama server is not running. Please start 'ollama serve'."
                    ) from e
        except Exception as e:
            logger.error(f"[LLM] Connection error: {e}")

    def stream_chat(
        self,
        model: str,
        messages: List[Dict[str, Any]],
        tools: Optional[List[Dict[str, Any]]] = None,
        url: Optional[str] = None,
        keep_alive: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None,
    ) -> Generator[Dict[str, Any], None, None]:
        """
        Sends a chat request to the LLM API and yields tokens as they are generated.

        Args:
            model (str): The name of the model to use.
            messages (List[Dict[str, Any]]): A list of message objects.
            tools (Optional[List[Dict[str, Any]]]): List of tool definitions for function calling.
            url (Optional[str]): Override the base URL for this specific request.
            keep_alive (Optional[str]): Controls how long to keep the loaded model in memory.
            options (Optional[Dict[str, Any]]): Additional options for the model.

        Yields:
            Dict[str, Any]: A dictionary containing the current state of the stream.
            
        Raises:
            RuntimeError: If a critical error occurs during the streaming process.
        """
        
        # Determine URL based on provider
        if self.provider == "ollama":
            final_url = url or f"{self.base_url}/api/generate"
            payload = {
                "model": model,
                "stream": True,
                "messages": messages,
            }
            if tools:
                payload["tools"] = tools
            if keep_alive:
                payload["keep_alive"] = keep_alive
            if options:
                payload["options"] = options

            try:
                with self.session.stream(
                    method="POST",
                    url=final_url,
                    json=payload,
                    timeout=120
                ) as response:
                    if response.status_code >= 400:
                        body = response.text
                        logger.error(f"[LLM] Ollama error {response.status_code}: {body}")
                        raise RuntimeError(f"Ollama API error {response.status_code}: {body}")

                    content = []
                    buf = ""

                    for chunk in response.iter_content(chunk_size=4096):
                        if isinstance(chunk, bytes):
                            chunk = chunk.decode("utf-8", errors="ignore")
                        
                        buf += chunk
                        
                        if buf.strip():
                            yield {"type": "sentence", "text": buf}

                    if buf.strip():
                        yield {"type": "complete", "text": buf.strip()}

            except requests.exceptions.ConnectionError as e:
                logger.warning(f"[LLM] Stream ConnectionError — trying to restart Ollama… ({e})")
                if self._try_restart_ollama():
                    logger.info("[LLM] Ollama restarted successfully, retrying stream.")
                    yield from self.stream_chat(model, messages, url, tools)
                    return
                raise RuntimeError(
                    f"Cannot connect to Ollama at {url or self.base_url}. "
                    "Make sure Ollama is installed and run: ollama serve"
                )
            except requests.exceptions.Timeout:
                logger.error("[LLM] Stream timed out.")
                raise RuntimeError("LLM stream timed out.")
            except Exception as e:
                logger.error(f"[LLM] Stream error: {type(e).__name__}: {e}")
                raise RuntimeError(f"LLM stream failed: {e}")

        elif self.provider == "openrouter":
            api_key = self._get_api_key()
            if not api_key:
                raise RuntimeError("OpenRouter API key is required. Configure it in config/api_keys.json.")

            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://jarvis.local",
                "X-Title": "JARVIS Elite Assistant",
            }

            models_to_try = [model]
            url_override = url or self.base_url

            try:
                with requests.Session() as client:
                    response = client.post(
                        f"{url_override}/chat/completions",
                        headers=headers,
                        json={
                            "model": model,
                            "messages": messages,
                            "stream": True,
                        },
                        timeout=120
                    )

                if response.status_code >= 400:
                    body = response.text
                    logger.error(f"[LLM] OpenRouter error {response.status_code}: {body}")
                    raise RuntimeError(f"OpenRouter API error {response.status_code}: {body}")

                for line in response.iter_lines():
                    if not line or line.startswith(b"data: "):
                        continue
                    data_str = line.decode("utf-8", errors="ignore")
                    if data_str == "[DONE]":
                        break
                    try:
                        obj = json.loads(data_str)
                        delta = obj.get("choices", [{}])[0].get("delta", {}).get("content", "")
                        if delta:
                            yield {"type": "sentence", "text": delta}
                    except Exception:
                        pass

            except Exception as e:
                logger.error(f"[LLM] OpenRouter stream error: {e}")
                raise RuntimeError(f"OpenRouter stream failed: {e}")

    def chat(self, model: str, messages: List[Dict[str, Any]]) -> str:
        """
        Sends a non-streaming chat request and waits for the full response.

        Args:
            model (str): The name of the model to use.
            messages (List[Dict[str, Any]]): A list of message objects.

        Returns:
            str: The complete response text from the model.
            
        Raises:
            RuntimeError: If the request fails.
        """
        
        if self.provider == "ollama":
            url = f"{self.base_url}/api/generate"
            payload = {
                "model": model,
                "stream": False,
                "messages": messages,
            }

            try:
                response = self.session.post(url, json=payload, timeout=60)
                response.raise_for_status()
                
                if response.status_code == 200:
                    data = response.json()
                    return data.get("response", "")
                else:
                    logger.error(f"Ollama returned status code: {response.status_code}")
                    raise RuntimeError(f"API returned status code: {response.status_code}")

            except Exception as e:
                logger.error(f"[LLM] Non-stream chat error: {e}")
                raise

        elif self.provider == "openrouter":
            api_key = self._get_api_key()
            if not api_key:
                raise RuntimeError("OpenRouter API key is required.")

            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://jarvis.local",
                "X-Title": "JARVIS Elite Assistant",
            }

            try:
                response = self.session.post(
                    self.base_url,
                    headers=headers,
                    json={
                        "model": model,
                        "messages": messages,
                        "stream": False,
                    },
                    timeout=60
                )
                response.raise_for_status()
                
                if response.status_code == 200:
                    data = response.json()
                    return data.get("choices", [{}])[0].get("message", {}).get("content", "")
                else:
                    logger.error(f"OpenRouter returned status code: {response.status_code}")
                    raise RuntimeError(f"API returned status code: {response.status_code}")

            except Exception as e:
                logger.error(f"[LLM] Non-stream chat error: {e}")
                raise

    def _try_restart_ollama(self) -> bool:
        """
        Attempts to restart the Ollama process if it appears to be unresponsive.
        
        Returns:
            bool: True if a restart was attempted and connection restored, False otherwise.
        """
        try:
            import subprocess
            result = subprocess.run(['ollama', 'serve'], capture_output=True, text=True, timeout=10)
            return "already running" not in result.stderr.lower() or result.returncode == 0
        except Exception:
            return False


def create_client(base_url: str = "http://127.0.0.1:11434", provider: str = "ollama") -> LLMClient:
    """Factory function to create an LLMClient instance."""
    return LLMClient(base_url=base_url, provider=provider)
