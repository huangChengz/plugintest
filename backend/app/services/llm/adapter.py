"""
LLM Adapter - Supports OpenAI, Claude, and Zhipu (智谱) providers.
"""
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
import json
import httpx
from app.models.llm import LLMConfig, LLMProvider


class LLMAdapterBase(ABC):
    """Base class for LLM adapters."""

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.75,
        max_tokens: int = 4000,
        top_p: float = 0.95,
        **kwargs
    ) -> str:
        """Generate content using the LLM."""
        pass


class OpenAIAdapter(LLMAdapterBase):
    """OpenAI API adapter."""

    def __init__(self, config: LLMConfig):
        self.config = config
        self.api_key = config.api_key
        self.api_base = config.api_base or "https://api.openai.com/v1"
        self.model = config.model_name

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.75,
        max_tokens: int = 4000,
        top_p: float = 0.95,
        **kwargs
    ) -> str:
        """Generate content using OpenAI API."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "top_p": top_p
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self.api_base}/chat/completions",
                headers=headers,
                json=payload
            )
            response.raise_for_status()
            result = response.json()

            return result["choices"][0]["message"]["content"]


class ClaudeAdapter(LLMAdapterBase):
    """Claude API adapter."""

    def __init__(self, config: LLMConfig):
        self.config = config
        self.api_key = config.api_key
        self.api_base = config.api_base or "https://api.anthropic.com/v1"
        self.model = config.model_name

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.75,
        max_tokens: int = 4000,
        top_p: float = 0.95,
        **kwargs
    ) -> str:
        """Generate content using Claude API."""
        headers = {
            "x-api-key": self.api_key,
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01"
        }

        # Claude uses different parameter names
        messages = []
        if system_prompt:
            # Claude uses a special system message format
            messages.append({"role": "user", "content": f"\n\nSystem: {system_prompt}\n\n"})
        messages.append({"role": "user", "content": prompt})

        # Claude uses max_tokens_to_sample instead of max_tokens
        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens_to_sample": max_tokens,
            "temperature": temperature
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self.api_base}/messages",
                headers=headers,
                json=payload
            )
            response.raise_for_status()
            result = response.json()

            return result["content"][0]["text"]


class ZhipuAdapter(LLMAdapterBase):
    """Zhipu (智谱) API adapter."""

    def __init__(self, config: LLMConfig):
        self.config = config
        self.api_key = config.api_key
        self.api_base = config.api_base or "https://open.bigmodel.cn/api/paas/v4"
        self.model = config.model_name

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.75,
        max_tokens: int = 4000,
        top_p: float = 0.95,
        **kwargs
    ) -> str:
        """Generate content using Zhipu API."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "top_p": top_p
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self.api_base}/chat/completions",
                headers=headers,
                json=payload
            )
            response.raise_for_status()
            result = response.json()

            return result["choices"][0]["message"]["content"]


class CustomAdapter(LLMAdapterBase):
    """Custom API adapter for other LLM providers."""

    def __init__(self, config: LLMConfig):
        self.config = config
        self.api_key = config.api_key
        self.api_base = config.api_base
        self.model = config.model_name

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.75,
        max_tokens: int = 4000,
        top_p: float = 0.95,
        **kwargs
    ) -> str:
        """Generate content using custom API."""
        if not self.api_base:
            raise ValueError("Custom API requires api_base to be set")

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "top_p": top_p
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self.api_base}/chat/completions",
                headers=headers,
                json=payload
            )
            response.raise_for_status()
            result = response.json()

            return result["choices"][0]["message"]["content"]


def get_llm_adapter(config: LLMConfig) -> LLMAdapterBase:
    """Get the appropriate LLM adapter based on provider."""
    adapters = {
        LLMProvider.OPENAI: OpenAIAdapter,
        LLMProvider.CLAUDE: ClaudeAdapter,
        LLMProvider.ZHIPU: ZhipuAdapter,
        LLMProvider.CUSTOM: CustomAdapter
    }

    adapter_class = adapters.get(config.provider)
    if not adapter_class:
        raise ValueError(f"Unsupported LLM provider: {config.provider}")

    return adapter_class(config)


async def generate_with_config(
    config: LLMConfig,
    prompt: str,
    system_prompt: Optional[str] = None,
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
    top_p: Optional[float] = None
) -> str:
    """Generate content using a specific LLM configuration."""
    adapter = get_llm_adapter(config)

    # Use config values if not overridden
    temp = temperature if temperature is not None else config.temperature / 100.0
    tokens = max_tokens or config.max_tokens
    p = top_p if top_p is not None else config.top_p / 100.0

    return await adapter.generate(
        prompt=prompt,
        system_prompt=system_prompt or config.system_prompt,
        temperature=temp,
        max_tokens=tokens,
        top_p=p
    )
