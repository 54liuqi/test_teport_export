# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本实现全局日志模块。

主要功能：
    - 初始化系统 logger
    - 输出统一格式日志
"""

import logging


def setup_logger():
    logger = logging.getLogger("auto_test_system")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        console_handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "[%(asctime)s] [%(levelname)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    return logger