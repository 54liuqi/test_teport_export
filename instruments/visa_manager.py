# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本实现 VISA 仪器资源管理。
"""

import pyvisa
from core.logger import setup_logger

logger = setup_logger()


class VisaInstrumentManager:
    def __init__(self):
        self.rm = None

    def open_resource_manager(self):
        try:
            self.rm = pyvisa.ResourceManager()
            logger.info("VISA ResourceManager 初始化成功")
            return self.rm
        except Exception as e:
            logger.error(f"VISA ResourceManager 初始化失败: {e}")
            return None

    def list_resources(self):
        if self.rm is None:
            self.open_resource_manager()

        if self.rm is None:
            logger.error("ResourceManager 初始化失败，无法列出资源")
            return []

        try:
            resources = self.rm.list_resources()
            logger.info(f"查找到资源: {resources}")
            return resources
        except Exception as e:
            logger.error(f"列出仪器资源失败: {e}")
            return []

    def connect_instrument(self, resource_name: str, timeout=5000):
        if self.rm is None:
            self.open_resource_manager()

        if self.rm is None:
            logger.error("ResourceManager 初始化失败，无法连接仪器")
            return None

        try:
            inst = self.rm.open_resource(resource_name)
            inst.timeout = timeout
            idn = inst.query("*IDN?")
            logger.info(f"仪器连接成功: {resource_name}, IDN={idn.strip()}")
            return inst
        except Exception as e:
            logger.error(f"仪器连接失败: {resource_name}, 错误信息: {e}")
            return None