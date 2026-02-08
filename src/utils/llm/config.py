"""YAML配置加载器 - 支持热加载"""

import os
import yaml
import logging
import threading
from typing import Dict, Any, Optional, Callable
from pathlib import Path

logger = logging.getLogger(__name__)


class LLMConfig:
    """支持热加载的YAML配置"""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls, config_path: str = None):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, config_path: str = None):
        if self._initialized:
            return
        
        self._config_path = config_path or os.getenv("LLM_CONFIG_PATH", "config/llm_config.yaml")
        self._config: Dict[str, Any] = {}
        self._callbacks: list[Callable] = []
        self._watch_thread: Optional[threading.Thread] = None
        self._stop_watch = threading.Event()
        self._last_mtime: float = 0
        
        self._load()
        self._initialized = True
        logger.info(f"LLMConfig initialized with config_path: {self._config_path}")
    
    def _load(self) -> None:
        """从YAML文件加载配置"""
        try:
            path = Path(self._config_path)
            if not path.exists():
                raise FileNotFoundError(f"Config file not found: {self._config_path}")
            
            self._last_mtime = path.stat().st_mtime
            
            with open(path, 'r', encoding='utf-8') as f:
                self._config = yaml.safe_load(f) or {}
            
            logger.info("Config loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            raise
    
    def reload(self) -> None:
        """手动重新加载配置"""
        old_config = self._config.copy()
        self._load()
        self._notify_change(old_config)
    
    def _notify_change(self, old_config: Dict[str, Any]) -> None:
        """通知配置变更"""
        for callback in self._callbacks:
            try:
                callback(self._config, old_config)
            except Exception as e:
                logger.error(f"Config change callback failed: {e}")
    
    def start_watch(self, interval: float = 5.0) -> None:
        """启动配置监控"""
        if self._watch_thread is not None and self._watch_thread.is_alive():
            logger.warning("Config watch already started")
            return
        
        self._stop_watch.clear()
        self._watch_thread = threading.Thread(
            target=self._watch_loop,
            args=(interval,),
            daemon=True,
            name="llm-config-watch"
        )
        self._watch_thread.start()
        logger.info("Config watch started")
    
    def stop_watch(self) -> None:
        """停止配置监控"""
        self._stop_watch.set()
        if self._watch_thread is not None:
            self._watch_thread.join(timeout=10)
            self._watch_thread = None
        logger.info("Config watch stopped")
    
    def _watch_loop(self, interval: float) -> None:
        """监控循环"""
        import time
        
        while not self._stop_watch.is_set():
            try:
                path = Path(self._config_path)
                if path.exists():
                    current_mtime = path.stat().st_mtime
                    if current_mtime > self._last_mtime:
                        logger.info("Config file changed, reloading...")
                        old_config = self._config.copy()
                        self._load()
                        self._notify_change(old_config)
            except Exception as e:
                logger.error(f"Error in config watch: {e}")
            
            time.sleep(interval)
    
    def add_change_callback(self, callback: Callable) -> None:
        """添加配置变更回调"""
        self._callbacks.append(callback)
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        return value if value is not None else default
    
    def get_section(self, section: str) -> Dict[str, Any]:
        """获取配置章节"""
        return self._config.get(section, {})
    
    @property
    def config_path(self) -> str:
        return self._config_path
    
    @property
    def config(self) -> Dict[str, Any]:
        return self._config.copy()
