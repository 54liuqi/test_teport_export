# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本实现 DUT 上位机控制示例。
"""

from core.logger import setup_logger

logger = setup_logger()


class DUTController:
    def __init__(self):
        pass

    def connect(self):
        logger.info("DUT连接成功（示例/模拟模式）")
        return True

    def configure_tx_mode(self, freq_hz=1e9, power_dbm=0):
        logger.info(f"DUT配置发射模式: freq={freq_hz} Hz, power={power_dbm} dBm")

    def start_tx(self):
        logger.info("DUT开始发射")

    def stop_tx(self):
        logger.info("DUT停止发射")