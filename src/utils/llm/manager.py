"""LLM服务管理器 - 统一入口"""

import os
import logging
import threading
from typing import Any, Dict, Optional

from .config import LLMConfig
from .providers import (
    OpenAIProvider,
    AnthropicProvider,
    CozeProvider,
    CustomProvider,
    BaseLLMProvider,
)
from .exceptions import (
    ProviderNotFoundError,
    ProviderNotEnabledError,
)

logger = logging.getLogger(__name__)


class LLMManager:
    """LLM服务管理器 - 统一入口"""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._config = LLMConfig()
        self._providers: Dict[str, BaseLLMProvider] = {}
        self._client_cache: Dict[str, Any] = {}
        self._lock = threading.Lock()
        
        self._register_providers()
        self._setup_config_watch()
        
        self._initialized = True
        logger.info("LLMManager initialized")
    
    def _register_providers(self) -> None:
        """注册所有Provider"""
        providers_config = self._config.get_section("providers")
        
        for name, cfg in providers_config.items():
            if not isinstance(cfg, dict):
                continue
            
            if not cfg.get("enabled", False):
                logger.debug(f"Provider '{name}' is disabled")
                continue
            
            try:
                if name == "openai":
                    self._providers[name] = OpenAIProvider(cfg)
                elif name == "anthropic":
                    self._providers[name] = AnthropicProvider(cfg)
                elif name == "coze":
                    self._providers[name] = CozeProvider(cfg)
                elif name == "custom":
                    self._providers[name] = CustomProvider(cfg)
                else:
                    logger.warning(f"Unknown provider: {name}")
                    continue
                
                logger.info(f"Provider '{name}' registered")
                
            except Exception as e:
                logger.error(f"Failed to register provider '{name}': {e}")
    
    def _setup_config_watch(self) -> None:
        """设置配置热加载"""
        advanced_config = self._config.get_section("advanced")
        watch_interval = advanced_config.get("config_watch_interval", 5.0)
        
        def on_config_change(new_config: Dict, old_config: Dict):
            logger.info("Config changed, reinitializing providers...")
            with self._lock:
                self._providers.clear()
                self._client_cache.clear()
                self._register_providers()
        
        self._config.add_change_callback(on_config_change)
        self._config.start_watch(watch_interval)
    
    def get_provider(self, provider_name: str) -> BaseLLMProvider:
        """获取Provider实例"""
        if provider_name not in self._providers:
            raise ProviderNotFoundError(
                f"Provider '{provider_name}' not found. "
                f"Available providers: {list(self._providers.keys())}"
            )
        return self._providers[provider_name]
    
    def get_client(
        self,
        provider_name: str = None,
        agent_name: str = None,
        tool_name: str = None,
        **kwargs
    ) -> Any:
        """获取LLM客户端
        
        优先级:
        1. tool_name对应配置中的provider
        2. agent_name对应配置中的provider
        3. provider_name参数
        4. default_provider配置
        """
        provider = provider_name
        
        if tool_name:
            tool_config = self._config.get_section("tools").get(tool_name, {})
            provider = tool_config.get("provider", provider)
        
        if agent_name:
            agent_config = self._config.get_section("agents").get(agent_name, {})
            provider = agent_config.get("provider", provider)
        
        provider = provider or self._config.get("default_provider", "coze")
        
        if provider not in self._providers:
            raise ProviderNotEnabledError(
                f"Provider '{provider}' is not enabled"
            )
        
        provider_obj = self._providers[provider]
        
        merged_kwargs = self._merge_kwargs(provider, agent_name, tool_name, **kwargs)
        
        advanced_config = self._config.get_section("advanced")
        cache_enabled = advanced_config.get("cache_llm_clients", True)
        
        cache_key = self._get_cache_key(provider, merged_kwargs)
        
        if cache_enabled and cache_key in self._client_cache:
            return self._client_cache[cache_key]
        
        client = provider_obj.get_client(**merged_kwargs)
        
        if cache_enabled:
            self._client_cache[cache_key] = client
        
        return client
    
    def _merge_kwargs(
        self,
        provider: str,
        agent_name: str = None,
        tool_name: str = None,
        **kwargs
    ) -> Dict[str, Any]:
        """合并配置参数"""
        merged = kwargs.copy()
        
        config = {}
        if tool_name:
            config = self._config.get_section("tools").get(tool_name, {})
        elif agent_name:
            config = self._config.get_section("agents").get(agent_name, {})
        
        for key in ["model", "temperature", "timeout", "streaming"]:
            if key not in merged:
                if key in config:
                    merged[key] = config.get(key)
        
        return merged
    
    def _get_cache_key(self, provider: str, kwargs: Dict) -> str:
        """生成缓存key"""
        parts = [provider]
        for key in ["model", "temperature"]:
            if key in kwargs:
                parts.append(f"{key}={kwargs[key]}")
        return ":".join(parts)
    
    def list_providers(self) -> list:
        """列出所有已注册的Provider"""
        return list(self._providers.keys())
    
    def get_provider_info(self, provider_name: str) -> Dict:
        """获取Provider信息"""
        provider = self.get_provider(provider_name)
        return {
            "name": provider_name,
            "type": provider.get_provider_type(),
            "default_model": provider.default_model,
            "base_url": provider.base_url,
            "configured": bool(provider.api_key),
        }
    
    def clear_cache(self) -> None:
        """清空客户端缓存"""
        with self._lock:
            self._client_cache.clear()
        logger.info("Client cache cleared")
    
    def reload(self) -> None:
        """重新加载配置"""
        self._config.reload()
        logger.info("Config reloaded")
