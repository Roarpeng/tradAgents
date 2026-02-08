"""
日志配置文件
用于配置项目的日志级别和输出格式
"""

import os
import logging
import sys
import warnings
from logging.handlers import RotatingFileHandler


# ===== 尽早设置环境变量和警告过滤器（在导入时就执行） =====

# 禁用 pip root 用户警告
os.environ.setdefault('PIP_DISABLE_PIP_VERSION_CHECK', '1')
os.environ.setdefault('PYTHONDONTWRITEBYTECODE', '1')

# 尽早设置警告过滤器（在日志配置之前）
warnings.filterwarnings(
    "ignore",
    message="Running pip as the 'root' user",
    category=UserWarning
)

warnings.filterwarnings(
    "ignore",
    message="resource_tracker: There appear to",
    category=UserWarning
)

warnings.filterwarnings(
    "ignore",
    message="There appear to be .* leaked semaphore objects",
    category=UserWarning
)


def configure_logging():
    """配置日志系统"""
    # 禁用不必要的警告
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("cozeloop._noop").setLevel(logging.ERROR)

    # 配置应用日志
    log_file = "/app/work/logs/bypass/app.log"
    log_format = "%(asctime)s %(levelname)s %(name)s: %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"

    # 配置根日志记录器
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    # 如果已经配置过，不再重复配置
    if root_logger.handlers:
        return

    # 文件处理器（自动轮转）
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=104857600,  # 100MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(logging.Formatter(log_format, date_format))

    # 控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter(log_format, date_format))

    # 添加处理器
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)


# 在导入时自动配置
configure_logging()
