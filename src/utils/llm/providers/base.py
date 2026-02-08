"""Provider抽象基类"""

import os
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class BaseLLMProvider(ABC):
    """LLM Provider抽象基类"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self._default_base_url = ""
        self._resolve_config()
    
    def _resolve_config(self) -> None:
        """解析配置 - 配置文件优先"""
        self.api_key = self._resolve_value(
            self.config.get("api_key"),
            self.config.get("api_key_env")
        )
        self.base_url = self._resolve_value(
            self.config.get("base_url"),
            self.config.get("base_url_env"),
            self._default_base_url
        )
        self.default_model = self.config.get("default_model", "")
    
    def _resolve_value(
        self,
        config_value: Any,
        env_key: str = None,
        default: Any = None
    ) -> Any:
        """解析值: 配置文件 > 环境变量 > 默认值"""
        if config_value is not None and config_value != "":
            return config_value
        
        if env_key:
            env_value = os.getenv(env_key)
            if env_value is not None and env_value != "":
                return env_value
        
        return default
    
    @abstractmethod
    def get_client(self, **kwargs) -> Any:
        """获取LLM客户端实例"""
        pass
    
    @abstractmethod
    def get_provider_type(self) -> str:
        """返回Provider类型标识"""
        pass
    
    def supports_streaming(self) -> bool:
        """是否支持流式输出"""
        return True
    
    def validate(self) -> bool:
        """验证Provider配置是否有效"""
        return bool(self.api_key or self.config.get("api_key_env"))
