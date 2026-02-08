"""OpenAI Provider"""

from typing import Any, Dict, Optional
from langchain_openai import ChatOpenAI
from langchain_openai import OpenAI as OpenAILLM

from .base import BaseLLMProvider


class OpenAIProvider(BaseLLMProvider):
    """OpenAI API Provider"""
    
    _provider_type = "openai"
    
    def __init__(self, config: Dict[str, Any]):
        self._default_base_url = "https://api.openai.com/v1"
        super().__init__(config)
    
    def get_client(
        self,
        model: str = None,
        temperature: float = 0.7,
        streaming: bool = True,
        timeout: Optional[int] = None,
        **kwargs
    ) -> ChatOpenAI:
        """获取OpenAI客户端"""
        extra_body = kwargs.pop("extra_body", {})
        
        return ChatOpenAI(
            model=model or self.default_model or "gpt-4o",
            api_key=self.api_key,
            base_url=self.base_url if self.base_url else None,
            temperature=temperature,
            streaming=streaming,
            timeout=timeout,
            extra_body=extra_body,
            **kwargs
        )
    
    def get_provider_type(self) -> str:
        return self._provider_type
    
    def get_sync_client(
        self,
        model: str = None,
        temperature: float = 0.7,
        **kwargs
    ) -> OpenAILLM:
        """获取同步OpenAI客户端"""
        return OpenAILLM(
            model=model or self.default_model or "gpt-4o",
            api_key=self.api_key,
            base_url=self.base_url if self.base_url else None,
            temperature=temperature,
            **kwargs
        )
