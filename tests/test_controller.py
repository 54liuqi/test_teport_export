# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本实现自动测试控制模块。

主要功能：
    - 从系统配置中读取测试执行列表
    - 按顺序执行测试
    - 汇总测试结果并写入 CSV
"""

from core.logger import setup_logger
from core.utils import safe_get
from reports.summary_writer import SummaryWriter
from tests.spectrum_scan_test import SpectrumScanTest
from tests.marker_test import MarkerTest
from tests.siggen_fsva_path_test import SiggenFsvaPathTest
from tests.smw_fsva_obw_test import SmwFsvaObwTest

logger = setup_logger()


def get_test_instance(test_name: str, system_config: dict):
    test_map = {
        "spectrum_scan_test": SpectrumScanTest,
        "marker_test": MarkerTest,
        "siggen_fsva_path_test": SiggenFsvaPathTest,
        "smw_fsva_obw_test": SmwFsvaObwTest,
    }

    test_class = test_map.get(test_name)
    if test_class is None:
        logger.error(f"未找到测试项: {test_name}")
        return None

    return test_class(system_config)


def run_selected_tests(system_config: dict):
    enabled_tests = safe_get(system_config, ["tests", "enabled_tests"], [])
    logger.info(f"计划执行测试列表: {enabled_tests}")

    summary_rows = []

    for test_name in enabled_tests:
        logger.info(f"开始执行测试: {test_name}")
        test_instance = get_test_instance(test_name, system_config)

        if test_instance is None:
            summary_rows.append({
                "timestamp": "",
                "test_name": test_name,
                "status": "ERROR",
                "summary": "未找到测试项",
                "pdf_path": ""
            })
            continue

        try:
            result = test_instance.run()
            if isinstance(result, dict):
                summary_rows.append(result)
            logger.info(f"测试完成: {test_name}")
        except Exception as e:
            logger.error(f"测试执行异常: {test_name}, 错误: {e}")
            summary_rows.append({
                "timestamp": "",
                "test_name": test_name,
                "status": "ERROR",
                "summary": str(e),
                "pdf_path": ""
            })

    SummaryWriter().write_rows(summary_rows)