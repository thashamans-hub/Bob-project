import logging
import asyncio
from typing import Optional, Dict, Any, Callable

logger = logging.getLogger(__name__)


class OpenAILLM:
    def __init__(
        self,
        api_key: str,
        model: str = "gpt-3.5-turbo",
        max_tokens: int = 2048,
        temperature: float = 0.7,
        system_prompt: str = "You are a helpful assistant."
    ):
        self.api_key = api_key
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.system_prompt = system_prompt

        try:
            import openai
            self.client = openai.OpenAI(api_key=api_key)
        except ImportError:
            logger.error("OpenAI library not installed. Please run `pip install openai`.")
            raise

    def generate(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Generates a text response from the LLM.
        
        Args:
            prompt: The user input string.
            context: Optional dictionary of additional context (currently unused but reserved).
            max_tokens: Maximum tokens for generation.
            temperature: Sampling temperature.
            
        Returns:
            Dictionary containing response, model used, and tokens used, or error info.
        """
        current_max = max_tokens or self.max_tokens
        current_temp = temperature or self.temperature

        # Validate API key before attempting call
        if not self.api_key:
            logger.error("OpenAI API key is missing.")
            return {"error": "No API key provided"}

        try:
            full_prompt = f"{self.system_prompt}\n\n{prompt}"

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=current_temp,
                max_tokens=current_max
            )

            return {
                "response": response.choices[0].message.content,
                "model_used": self.model,
                "tokens_used": response.usage.total_tokens if hasattr(response, 'usage') else None
            }
            
        except openai.error.RateLimitError as e:
            logger.warning(f"Rate limit hit for OpenAI API. Error: {e}")
            return {"error": f"Rate limited by provider: {str(e)}"}
        except openai.error.APIError as e:
            logger.error(f"API error from OpenAI: {e}")
            return {"error": f"API connection failed or invalid response: {str(e)}"}
        except openai.error.AuthenticationError as e:
            logger.error(f"Authentication failed for OpenAI API. Check key.")
            return {"error": f"Authentication failed: {str(e)}"}
        except Exception as e:
            logger.error(f"Unexpected error in LLM generation: {e}")
            return {"error": str(e)}

    async def generate_async(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Async wrapper for generate to support concurrent calls if needed.
        Currently delegates to synchronous method but keeps interface consistent.
        """
        return await asyncio.to_thread(self.generate, prompt, context, max_tokens, temperature)

    def stream_response(
        self,
        prompt: str,
        callback: Callable[[str], None],  # (chunk: str) -> None
        context: Optional[Dict[str, Any]] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Streams the response in chunks.
        Expects callback to handle partial text.
        
        Returns:
            Status dict (success/failure).
        """
        if self.api_key is None:
            return {"error": "No API key provided"}

        current_max = max_tokens or self.max_tokens
        current_temp = temperature or self.temperature
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=current_temp,
                max_tokens=current_max,
                stream=True
            )

            accumulated_text = ""
            full_content = ""
            
            for chunk in response:
                if chunk.choices and len(chunk.choices) > 0:
                    delta = chunk.choices[0].delta
                    content = delta.content if hasattr(delta, "content") else ""
                    
                    if content:
                        accumulated_text += content
                        callback(content)
            
            return {"status": "success", "response": accumulated_text}
            
        except openai.error.APIError as e:
            logger.error(f"Streaming API error: {e}")
            return {"error": str(e), "response": accumulated_text}
        except Exception as e:
            logger.error(f"Unexpected error during streaming: {e}")
            return {"error": str(e)}

    def is_connected(self) -> bool:
        """Quick check to see if the client can be instantiated (basic connectivity logic implied)."""
        return self.client is not None and self.api_key is not None
