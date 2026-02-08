"""Custom Provider - 支持任意OpenAI兼容API"""

from typing import Any, Dict, List, Optional
from langchain_openai import ChatOpenAI

from .base import BaseLLMProvider


class CustomProvider(BaseLLMProvider):
    """Custom API Provider - 支持任意OpenAI兼容API"""
    
    _provider_type = "custom"
    
    def __init__(self, config: Dict[str, Any]):
        self._default_base_url = ""
        self._custom_headers = config.get("headers", {})
        super().__init__(config)
    
    def get_client(
        self,
        model: str = None,
        temperature: float = 0.7,
        streaming: bool = True,
        timeout: Optional[int] = None,
        **kwargs
    ) -> ChatOpenAI:
        """获取Custom客户端"""
        extra_body = kwargs.pop("extra_body", {})
        
        headers = self._custom_headers.copy()
        
        if self.api_key and "Authorization" not in headers:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        return ChatOpenAI(
            model=model or self.default_model,
            api_key=self.api_key if self.api_key else "not-needed",
            base_url=self.base_url,
            temperature=temperature,
            streaming=streaming,
            timeout=timeout,
            extra_body=extra_body if extra_body else None,
            **kwargs
        )
    
    def get_provider_type(self) -> str:
        return self._provider_type
    
    def validate(self) -> bool:
        """验证Custom Provider配置"""
        if not self.base_url:
            return False
        return True
