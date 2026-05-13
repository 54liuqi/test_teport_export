# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本定义工程静态路径配置。
"""

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUTPUT_DIR = os.path.join(BASE_DIR, "output")
IMAGE_DIR = os.path.join(OUTPUT_DIR, "images")
PDF_DIR = os.path.join(OUTPUT_DIR, "pdf")
SUMMARY_DIR = os.path.join(OUTPUT_DIR, "summary")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

DEFAULT_CONFIG_FILE = os.path.join(BASE_DIR, "config", "test_config1.json")