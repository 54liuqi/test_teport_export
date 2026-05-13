# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本用于加载系统级 JSON 配置文件。
"""

import json
from config.settings import DEFAULT_CONFIG_FILE
from core.logger import setup_logger

logger = setup_logger()


def load_json_config(config_file):
    try:
        with open(config_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        logger.info(f"配置文件加载成功: {config_file}")
        return data
    except Exception as e:
        logger.error(f"配置文件加载失败: {config_file}, 错误: {e}")
        return {}


def get_system_config():
    return load_json_config(DEFAULT_CONFIG_FILE)