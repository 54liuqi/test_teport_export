# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本为自动测试系统主入口。

主要功能：
    - 初始化日志
    - 加载系统级 JSON 配置
    - 调用测试控制模块执行指定测试
"""

from core.logger import setup_logger
from core.config_loader import get_system_config
from tests.test_controller import run_selected_tests


def main():
    logger = setup_logger()
    logger.info("自动测试系统启动")

    system_config = get_system_config()
    run_selected_tests(system_config)

    logger.info("自动测试系统结束")


if __name__ == "__main__":
    main()