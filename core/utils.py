# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本提供通用工具函数。
"""

import os
from datetime import datetime
from config.settings import BASE_DIR


def ensure_dir(path: str):
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)


def timestamp_str():
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def safe_get(data, keys, default=None):
    current = data
    for key in keys:
        if not isinstance(current, dict) or key not in current:
            return default
        current = current[key]
    return current


def to_abs_path(path_str: str):
    if not path_str:
        return ""
    if os.path.isabs(path_str):
        return path_str
    return os.path.join(BASE_DIR, path_str)