"""
项目初始化文件
在项目启动时自动加载配置
"""

# 配置日志
try:
    from src.config.logging_config import configure_logging
    configure_logging()
except ImportError:
    # 如果日志配置模块不可用，忽略
    pass
