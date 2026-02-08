"""Anthropic Provider"""

from typing import Any, Dict, Optional
from langchain_anthropic import ChatAnthropic
from langchain_anthropic import Anthropic as AnthropicLLM

from .base import BaseLLMProvider


class AnthropicProvider(BaseLLMProvider):
    """Anthropic API Provider"""
    
    _provider_type = "anthropic"
    
    def __init__(self, config: Dict[str, Any]):
        self._default_base_url = "https://api.anthropic.com/v1"
        super().__init__(config)
    
    def get_client(
        self,
        model: str = None,
        temperature: float = 0.7,
        streaming: bool = True,
        timeout: Optional[int] = None,
        **kwargs
    ) -> ChatAnthropic:
        """获取Anthropic客户端"""
        return ChatAnthropic(
            model=model or self.default_model or "claude-sonnet-4-20250514",
            api_key=self.api_key,
            base_url=self.base_url if self.base_url else None,
            temperature=temperature,
            timeout=timeout,
            **kwargs
        )
    
    def get_provider_type(self) -> str:
        return self._provider_type
    
    def get_sync_client(
        self,
        model: str = None,
        temperature: float = 0.7,
        **kwargs
    ) -> AnthropicLLM:
        """获取同步Anthropic客户端"""
        return AnthropicLLM(
            model=model or self.default_model or "claude-sonnet-4-20250514",
            api_key=self.api_key,
            base_url=self.base_url if self.base_url else None,
            temperature=temperature,
            **kwargs
        )
