"""Ollama API client for motivational quotes generation."""
import asyncio
import json
import logging
import time
from typing import Any, Dict, Optional
import aiohttp
from .const import OLLAMA_API_ENDPOINT, OLLAMA_TIMEOUT, CATEGORY_CONTEXTS

_LOGGER = logging.getLogger(__name__)


class OllamaClient:
    """Client for interacting with Ollama API."""

    def __init__(self, host: str, port: int = 11434):
        """Initialize the Ollama client."""
        self.host = host
        self.port = port
        self.base_url = f"http://{host}:{port}"
        self._session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session."""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=OLLAMA_TIMEOUT)
            )
        return self._session

    async def close(self):
        """Close the client session."""
        if self._session and not self._session.closed:
            await self._session.close()

    async def test_connection(self) -> bool:
        """Test connection to Ollama server."""
        try:
            session = await self._get_session()
            async with session.get(f"{self.base_url}/api/tags") as response:
                return response.status == 200
        except Exception as e:
            _LOGGER.error("Failed to connect to Ollama server: %s", e)
            return False

    async def generate_quote(
        self,
        model: str,
        category: str,
        custom_prompt: Optional[str] = None,
        system_prompt: Optional[str] = None,
        context: Optional[str] = None,
        formatting: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Generate a motivational quote using Ollama.
        
        Args:
            model: The LLM model to use
            category: Quote category
            custom_prompt: Optional custom prompt
            system_prompt: Optional system prompt override
            context: Optional context for the quote
            formatting: Optional formatting instructions
            
        Returns:
            Dictionary containing the generated quote and metadata
        """
        try:
            # Build the prompt (without formatting - formatting goes to system prompt)
            if custom_prompt:
                prompt = custom_prompt
            else:
                # Get category-specific context if no manual context provided
                category_context = CATEGORY_CONTEXTS.get(category, "")
                
                # Use provided context or fall back to category context
                effective_context = context or category_context
                
                _LOGGER.debug("Context selection: category=%s, manual_context=%s, category_context=%s, effective_context=%s", 
                            category, context, category_context, effective_context)
                
                # Build prompt without formatting (formatting handled separately)
                prompt = f"Generate a motivational quote in one line {effective_context}"
                prompt = prompt.strip()

            # Build system prompt with formatting instructions
            if not system_prompt:
                if category == "Custom Prompt":
                    base_system_prompt = "You are a motivational coach. Generate only the quote text without any additional formatting or attribution."
                else:
                    base_system_prompt = "You are a motivational coach specializing in productivity. Generate only the quote text without any additional formatting, quotation marks, or attribution."
                
                # Add formatting instructions to system prompt if provided
                if formatting and formatting.strip():
                    system_prompt = f"{base_system_prompt} Apply the following formatting style: {formatting.strip()}"
                else:
                    system_prompt = base_system_prompt
            else:
                # If custom system prompt provided, append formatting if available
                if formatting and formatting.strip():
                    system_prompt = f"{system_prompt} Apply the following formatting style: {formatting.strip()}"

            # Prepare the request payload
            payload = {
                "model": model,
                "system": system_prompt,
                "prompt": prompt,
                "stream": False
            }

            _LOGGER.debug("Generating quote with payload (prompt=%s chars, system=%s chars, formatting=%s): model=%s", 
                         len(prompt), len(system_prompt), formatting or "None", model)

            # START: Pure API timing measurement (only the HTTP request/response)
            generation_start = time.time()
            
            session = await self._get_session()
            async with session.post(
                f"{self.base_url}{OLLAMA_API_ENDPOINT}",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                if response.status != 200:
                    error_text = await response.text()
                    _LOGGER.error("Ollama API error: %s - %s", response.status, error_text)
                    raise Exception(f"Ollama API error: {response.status}")

                data = await response.json()
                raw_response = data.get("response", "No quote available")
                
                # END: Pure API timing measurement (before any response processing)
                generation_end = time.time()
                generation_time_ms = round((generation_end - generation_start) * 1000, 2)

            # Clean the response
            clean_quote = self._clean_quote(raw_response)

            # Calculate metadata
            char_count = len(clean_quote)
            word_count = len(clean_quote.split())

            result = {
                "quote": clean_quote,
                "raw_response": raw_response,
                "timestamp": asyncio.get_event_loop().time(),
                "system_prompt": system_prompt,
                "context": context or "",
                "formatting": formatting or "",  # NEW: Store formatting separately
                "model": model,
                "category": category,
                "char_count": char_count,
                "word_count": word_count,
                "source": "ollama",
                "api_status": "connected",
                "generation_time_ms": generation_time_ms,  # NEW: API call time
            }

            _LOGGER.info("Generated quote successfully: %s (API took %.2fms)", clean_quote, generation_time_ms)
            return result

        except asyncio.TimeoutError:
            _LOGGER.error("Timeout while generating quote")
            raise Exception("Timeout while generating quote")
        except Exception as e:
            _LOGGER.error("Error generating quote: %s", e)
            raise

    def _clean_quote(self, raw_response: str) -> str:
        """
        Clean the raw response to extract just the quote.
        
        Args:
            raw_response: Raw response from Ollama
            
        Returns:
            Cleaned quote text
        """
        if not raw_response:
            return "Unable to extract quote from response"

        # Remove <think>...</think> blocks
        import re
        cleaned = re.sub(r'<think>.*?</think>', '', raw_response, flags=re.DOTALL)
        
        # Remove any remaining XML-like tags
        cleaned = re.sub(r'<[^>]*>', '', cleaned)
        
        # Clean up whitespace and newlines
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        
        # If still empty, try alternative extraction
        if not cleaned:
            # Try to find content after </think> tag
            match = re.search(r'</think>\s*(.+)', raw_response, re.DOTALL)
            if match:
                cleaned = match.group(1).strip()
            else:
                # Take last non-empty line that doesn't contain XML tags
                lines = [line.strip() for line in raw_response.split('\n') if line.strip()]
                for line in reversed(lines):
                    if not re.search(r'<[^>]*>', line):
                        cleaned = line
                        break

        # Final fallback
        if not cleaned:
            cleaned = "Unable to extract quote from response"

        return cleaned

    async def get_available_models(self) -> list:
        """Get list of available models from Ollama server."""
        try:
            session = await self._get_session()
            async with session.get(f"{self.base_url}/api/tags") as response:
                if response.status == 200:
                    data = await response.json()
                    return [model["name"] for model in data.get("models", [])]
                return []
        except Exception as e:
            _LOGGER.error("Error getting available models: %s", e)
            return []
