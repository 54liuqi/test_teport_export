# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本实现 SMW200A + FSVA 联合 OBW 测试流程。

主要功能：
    - 连接 SMW200A 和 FSVA
    - 配置 SMW200A 输出矢量调制信号
    - 配置 FSVA 进行 OBW 测量
    - 单次扫描 10 次
    - 每次扫描保存：
        1. 原始数据图
        2. 仪器屏幕截图（若支持）
    - 所有结果统一写入一个 PDF 报告

说明：
    为避免报告为空：
    - 原始数据图和截图分别独立容错
    - 即使截图失败，只要原始数据图成功，也会写入 PDF
    - 即使 OBW 结果查询失败，也不会中断整份报告生成
"""

import os
import matplotlib.pyplot as plt

from tests.test_base import TestBase
from instruments.instrument_factory import InstrumentFactory
from instruments.fsva_driver import FSVADriver
from instruments.smw200a_driver import SMW200ADriver
from reports.report_models import TestReportData, ResultItem
from reports.pdf_report import PDFReportGenerator
from config.settings import IMAGE_DIR
from core.utils import ensure_dir, timestamp_str, safe_get, to_abs_path
from core.logger import setup_logger
from tests.scpi_sequences.smw_fsva_obw_test_scpi import (
    TEST_CONFIG,
    apply_smw_config,
    apply_fsva_obw_config,
)

logger = setup_logger()


class SmwFsvaObwTest(TestBase):
    def __init__(self, system_config):
        self.system_config = system_config
        ensure_dir(IMAGE_DIR)

    def _plot_trace(self, x_data, y_data, image_name, title):
        image_path = os.path.join(IMAGE_DIR, image_name)
        plt.figure(figsize=(10, 5))
        plt.plot([x / 1e6 for x in x_data], y_data, linewidth=1.2)
        plt.xlabel("Frequency (MHz)")
        plt.ylabel("Amplitude (dBm)")
        plt.title(title)
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(image_path, dpi=150)
        plt.close()
        return image_path

    def _capture_fsva_screen(self, fsva, image_name):
        image_path = os.path.join(IMAGE_DIR, image_name)
        return fsva.save_screenshot(image_path)

    def _query_obw_result(self, fsva):
        obw_info = {}
        try:
            obw_info["OBW (Hz)"] = fsva.inst.query("CALC:MARK:FUNC:POW:RES? OBW").strip()
        except Exception as e:
            obw_info["OBW (Hz)"] = f"N/A ({e})"
        return obw_info

    def run(self):
        timestamp = timestamp_str()
        company_name = safe_get(self.system_config, ["system", "company_name"], "N/A")
        logo_path = to_abs_path(safe_get(self.system_config, ["system", "logo_path"], ""))

        report_data = TestReportData(
            test_name="smw_fsva_obw_test",
            timestamp=timestamp,
            company_name=company_name,
            overall_status="PASS"
        )

        pdf_path = ""

        fsva_inst = InstrumentFactory.create_instrument_by_test(
            self.system_config, "smw_fsva_obw_test", "fsva"
        )
        smw_inst = InstrumentFactory.create_instrument_by_test(
            self.system_config, "smw_fsva_obw_test", "smw"
        )

        if fsva_inst is None or smw_inst is None:
            report_data.overall_status = "ERROR"
            report_data.result_items.append(ResultItem(
                title="Instrument Connection",
                status="ERROR",
                summary="OBW测试所需仪器连接失败"
            ))
            pdf_path = PDFReportGenerator().generate_report(report_data, logo_path=logo_path)
            return {
                "timestamp": timestamp,
                "test_name": "smw_fsva_obw_test",
                "status": report_data.overall_status,
                "summary": "OBW测试仪器连接失败",
                "pdf_path": pdf_path
            }

        fsva = FSVADriver(fsva_inst)
        smw = SMW200ADriver(smw_inst)

        try:
            logger.info("开始配置SMW200A")
            apply_smw_config(smw)

            logger.info("开始配置FSVA OBW测量")
            apply_fsva_obw_config(fsva)

            for i in range(TEST_CONFIG["repeat_count"]):
                logger.info(f"开始第 {i + 1} 次OBW单次扫描")
                fsva.single_sweep()

                image_paths = []
                x_data, y_data = [], []

                # 1. 采集原始数据并绘制原始图
                try:
                    x_data, y_data = fsva.get_trace_data()
                    logger.info(f"第 {i + 1} 次扫描，轨迹点数: {len(y_data)}")

                    if len(x_data) > 0 and len(y_data) > 0:
                        trace_image_path = self._plot_trace(
                            x_data,
                            y_data,
                            image_name=f"smw_fsva_obw_test_trace_{timestamp}_{i + 1}.png",
                            title=f"OBW Raw Trace Result {i + 1}"
                        )
                        image_paths.append(trace_image_path)
                    else:
                        logger.warning(f"第 {i + 1} 次扫描未获取到有效轨迹数据")
                except Exception as e:
                    logger.error(f"第 {i + 1} 次扫描原始轨迹获取/绘图失败: {e}")

                # 2. 抓仪器屏幕截图
                try:
                    screen_image_path = self._capture_fsva_screen(
                        fsva,
                        image_name=f"smw_fsva_obw_test_screen_{timestamp}_{i + 1}.png"
                    )
                    image_paths.append(screen_image_path)
                    logger.info(f"第 {i + 1} 次扫描截图保存成功: {screen_image_path}")
                except Exception as e:
                    logger.error(f"第 {i + 1} 次扫描截图失败: {e}")

                fsva_config = fsva.get_current_config()
                fsva_system = fsva.get_system_info()
                smw_state = smw.get_state()
                obw_info = self._query_obw_result(fsva)

                merged_config = {
                    "SMW Frequency (Hz)": str(TEST_CONFIG["smw_rf_freq_hz"]),
                    "SMW Power (dBm)": str(TEST_CONFIG["smw_rf_power_dbm"]),
                    "Modulation": TEST_CONFIG["modulation"],
                    "Symbol Rate (Hz)": str(TEST_CONFIG["symbol_rate_hz"]),
                    "Filter Type": TEST_CONFIG["filter_type"],
                    "Rolloff": str(TEST_CONFIG["rolloff"]),
                    "FSVA Detector": TEST_CONFIG["detector"],
                    "FSVA Sweep Time (s)": str(TEST_CONFIG["fsva_sweep_time_s"]),
                    **fsva_config
                }

                merged_system = {
                    **{f"FSVA {k}": v for k, v in fsva_system.items()},
                    **{f"SMW {k}": v for k, v in smw_state.items()}
                }

                result_status = "PASS"
                result_summary = "包含原始数据图与FSVA屏幕截图的OBW测试结果"

                if not image_paths:
                    result_status = "FAIL"
                    result_summary = "本次扫描未生成任何图片，请检查轨迹采集和截图功能"
                    report_data.overall_status = "FAIL"

                report_data.result_items.append(ResultItem(
                    title=f"OBW Measurement Result {i + 1}",
                    status=result_status,
                    image_paths=image_paths,
                    config_info=merged_config,
                    system_info=merged_system,
                    extra_info={
                        **obw_info,
                        "Scan Index": str(i + 1),
                        "Trace Point Count": str(len(y_data))
                    },
                    summary=result_summary
                ))

        except Exception as e:
            logger.error(f"OBW测试执行异常: {e}")
            report_data.overall_status = "ERROR"
            report_data.result_items.append(ResultItem(
                title="Test Execution Exception",
                status="ERROR",
                summary=str(e)
            ))
        finally:
            try:
                smw.rf_off()
            except Exception:
                pass

            try:
                fsva_inst.close()
            except Exception:
                pass

            try:
                smw_inst.close()
            except Exception:
                pass

        pdf_path = PDFReportGenerator().generate_report(report_data, logo_path=logo_path)

        return {
            "timestamp": timestamp,
            "test_name": "smw_fsva_obw_test",
            "status": report_data.overall_status,
            "summary": "SMW200A + FSVA OBW测试完成",
            "pdf_path": pdf_path
        }