"""Coze Provider - 保持现有兼容"""

import os
from typing import Any, Dict, Optional
from langchain_openai import ChatOpenAI

from coze_coding_utils.runtime_ctx.context import default_headers
from .base import BaseLLMProvider


class CozeProvider(BaseLLMProvider):
    """Coze SDK Provider (保持兼容)"""
    
    _provider_type = "coze"
    
    def __init__(self, config: Dict[str, Any]):
        self._default_base_url = ""
        super().__init__(config)
    
    def get_client(
        self,
        model: str = None,
        temperature: float = 0.7,
        streaming: bool = True,
        timeout: Optional[int] = None,
        ctx: Any = None,
        **kwargs
    ) -> ChatOpenAI:
        """获取Coze客户端"""
        extra_body = kwargs.pop("extra_body", {})
        
        thinking_type = kwargs.pop("thinking", "disabled")
        if thinking_type:
            extra_body["thinking"] = {"type": thinking_type}
        
        return ChatOpenAI(
            model=model or self.default_model or "doubao-seed-1-8-251228",
            api_key=self.api_key,
            base_url=self.base_url if self.base_url else None,
            temperature=temperature,
            streaming=streaming,
            timeout=timeout,
            extra_body=extra_body if extra_body else None,
            default_headers=default_headers(ctx) if ctx else {},
            **kwargs
        )
    
    def get_provider_type(self) -> str:
        return self._provider_type
