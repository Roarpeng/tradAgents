"""LLM服务模块 - 统一入口"""

from .config import LLMConfig
from .manager import LLMManager
from .exceptions import (
    LLMError,
    ProviderError,
    ProviderNotFoundError,
    ProviderNotEnabledError,
    ConfigurationError,
    APIKeyMissingError,
    ModelNotSupportedError,
    APIRequestError,
    RateLimitError,
    TokenLimitError,
)
from .providers import (
    BaseLLMProvider,
    OpenAIProvider,
    AnthropicProvider,
    CozeProvider,
    CustomProvider,
)

__all__ = [
    "LLMConfig",
    "LLMManager",
    "LLMError",
    "ProviderError",
    "ProviderNotFoundError",
    "ProviderNotEnabledError",
    "ConfigurationError",
    "APIKeyMissingError",
    "ModelNotSupportedError",
    "APIRequestError",
    "RateLimitError",
    "TokenLimitError",
    "BaseLLMProvider",
    "OpenAIProvider",
    "AnthropicProvider",
    "CozeProvider",
    "CustomProvider",
]


def get_llm_manager() -> LLMManager:
    """获取LLM管理器单例"""
    return LLMManager()


def get_client(**kwargs) -> Any:
    """快捷获取LLM客户端"""
    manager = get_llm_manager()
    return manager.get_client(**kwargs)
