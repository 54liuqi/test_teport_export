# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本实现测试汇总 CSV 输出。
"""

import csv
import os
from config.settings import SUMMARY_DIR
from core.utils import ensure_dir
from core.logger import setup_logger

logger = setup_logger()


class SummaryWriter:
    def __init__(self):
        ensure_dir(SUMMARY_DIR)
        self.summary_file = os.path.join(SUMMARY_DIR, "test_summary.csv")

    def write_rows(self, rows):
        file_exists = os.path.exists(self.summary_file)
        with open(self.summary_file, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=["timestamp", "test_name", "status", "summary", "pdf_path"]
            )
            if not file_exists:
                writer.writeheader()
            for row in rows:
                writer.writerow(row)

        logger.info(f"测试汇总已写入: {self.summary_file}")