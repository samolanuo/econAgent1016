"""
统一日志管理工具

提供标准化的日志配置和日志记录器获取函数。

ADDED: 2025-10-28 - 日志管理工具模块

Usage:
    from econagent_simulation.utils.logging import get_logger

    logger = get_logger(__name__)
    logger.info("This is an info message")
    logger.error("This is an error message")

Author: Claude Code
Created: 2025-10-28
"""

import logging
import os
from logging.handlers import RotatingFileHandler
from datetime import datetime


# 日志目录路径
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')

# 确保日志目录存在
os.makedirs(LOG_DIR, exist_ok=True)

# 日志格式
LOG_FORMAT = '[%(asctime)s] [%(name)s] [%(levelname)s] %(message)s'
DATE_FORMAT = '%Y-%m-%d %H:%M:%S'

# 默认日志级别
DEFAULT_LOG_LEVEL = logging.INFO


def get_logger(name: str, log_file: str = None, level: int = DEFAULT_LOG_LEVEL) -> logging.Logger:
    """
    获取配置好的日志记录器

    Args:
        name: 日志记录器名称,通常使用 __name__
        log_file: 日志文件名(可选),默认为 'dashboard.log'
        level: 日志级别,默认为 INFO

    Returns:
        logging.Logger: 配置好的日志记录器

    Example:
        >>> logger = get_logger(__name__)
        >>> logger.info("Application started")
    """
    # 创建日志记录器
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # 避免重复添加处理器
    if logger.handlers:
        return logger

    # 创建格式化器
    formatter = logging.Formatter(LOG_FORMAT, DATE_FORMAT)

    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # 文件处理器(带日志轮转)
    if log_file is None:
        log_file = 'dashboard.log'

    log_path = os.path.join(LOG_DIR, log_file)
    file_handler = RotatingFileHandler(
        log_path,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger


def log_function_call(logger: logging.Logger, func_name: str, **kwargs):
    """
    记录函数调用日志

    Args:
        logger: 日志记录器
        func_name: 函数名称
        **kwargs: 函数参数键值对

    Example:
        >>> logger = get_logger(__name__)
        >>> log_function_call(logger, "export_data", env=env, output_path="/path/to/file")
    """
    params_str = ', '.join(f'{k}={v}' for k, v in kwargs.items())
    logger.info(f"Calling {func_name}({params_str})")


def log_operation_result(logger: logging.Logger, operation: str, success: bool,
                         message: str = None, **details):
    """
    记录操作结果日志

    Args:
        logger: 日志记录器
        operation: 操作名称
        success: 是否成功
        message: 附加消息(可选)
        **details: 详细信息键值对

    Example:
        >>> logger = get_logger(__name__)
        >>> log_operation_result(logger, "export_data", True,
        ...                      file_path="/path/to/file", file_size=1024)
    """
    status = "SUCCESS" if success else "FAILED"
    log_message = f"Operation '{operation}' {status}"

    if message:
        log_message += f": {message}"

    if details:
        details_str = ', '.join(f'{k}={v}' for k, v in details.items())
        log_message += f" ({details_str})"

    if success:
        logger.info(log_message)
    else:
        logger.error(log_message)


# 预定义的日志记录器实例
dashboard_logger = get_logger('dashboard', 'dashboard.log')
export_logger = get_logger('export', 'export.log')
api_logger = get_logger('api', 'api.log')
