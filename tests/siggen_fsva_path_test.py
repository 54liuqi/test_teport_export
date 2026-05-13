# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本实现信号源 + 频谱仪联合测试流程。

主要功能：
    - 控制信号源输出指定频率和功率
    - 控制频谱仪扫描该频点
    - 验证链路是否可测到信号
"""

import os
import matplotlib.pyplot as plt

from tests.test_base import TestBase
from instruments.instrument_factory import InstrumentFactory
from instruments.fsva_driver import FSVADriver
from instruments.siggen_driver import SignalGeneratorDriver
from reports.report_models import TestReportData, ResultItem
from reports.pdf_report import PDFReportGenerator
from config.settings import IMAGE_DIR
from core.utils import ensure_dir, timestamp_str, safe_get, to_abs_path
from core.logger import setup_logger
from tests.scpi_sequences.siggen_fsva_path_scpi import TEST_CONFIG, apply_siggen_fsva_path_config

logger = setup_logger()


class SiggenFsvaPathTest(TestBase):
    def __init__(self, system_config):
        self.system_config = system_config
        ensure_dir(IMAGE_DIR)

    def _plot_trace(self, x_data, y_data, image_name):
        image_path = os.path.join(IMAGE_DIR, image_name)
        plt.figure(figsize=(10, 5))
        plt.plot([x / 1e6 for x in x_data], y_data, linewidth=1.2)
        plt.xlabel("Frequency (MHz)")
        plt.ylabel("Amplitude (dBm)")
        plt.title("Signal Generator to Spectrum Analyzer Path Test")
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(image_path, dpi=150)
        plt.close()
        return image_path

    def run(self):
        timestamp = timestamp_str()
        company_name = safe_get(self.system_config, ["system", "company_name"], "N/A")
        logo_path = to_abs_path(safe_get(self.system_config, ["system", "logo_path"], ""))

        report_data = TestReportData(
            test_name="siggen_fsva_path_test",
            timestamp=timestamp,
            company_name=company_name,
            overall_status="PASS"
        )

        pdf_path = ""

        fsva_inst = InstrumentFactory.create_instrument_by_test(
            self.system_config, "siggen_fsva_path_test", "fsva"
        )
        siggen_inst = InstrumentFactory.create_instrument_by_test(
            self.system_config, "siggen_fsva_path_test", "siggen"
        )

        if fsva_inst is None or siggen_inst is None:
            report_data.overall_status = "ERROR"
            report_data.result_items.append(ResultItem(
                title="Instrument Connection",
                status="ERROR",
                summary="联合测试所需仪器连接失败"
            ))
            pdf_path = PDFReportGenerator().generate_report(report_data, logo_path=logo_path)
            return {
                "timestamp": timestamp,
                "test_name": "siggen_fsva_path_test",
                "status": report_data.overall_status,
                "summary": "联合测试仪器连接失败",
                "pdf_path": pdf_path
            }

        fsva = FSVADriver(fsva_inst)
        siggen = SignalGeneratorDriver(siggen_inst)

        try:
            apply_siggen_fsva_path_config(siggen, fsva)

            fsva.single_sweep()
            x_data, y_data = fsva.get_trace_data()
            marker_info = fsva.find_peak_marker(x_data, y_data)

            peak_level = float(marker_info["Marker Level (dBm)"])
            status = "PASS" if peak_level >= TEST_CONFIG["min_peak_level_dbm"] else "FAIL"
            if status != "PASS":
                report_data.overall_status = "FAIL"

            image_path = self._plot_trace(
                x_data, y_data, f"siggen_fsva_path_test_{timestamp}.png"
            )

            fsva_config = fsva.get_current_config()
            fsva_sys = fsva.get_system_info()
            siggen_state = siggen.get_state()

            merged_config = {
                **{"SigGen Set Frequency (Hz)": str(TEST_CONFIG["siggen_freq_hz"])},
                **{"SigGen Set Power (dBm)": str(TEST_CONFIG["siggen_power_dbm"])},
                **fsva_config
            }

            merged_sys = {
                **{f"FSVA {k}": v for k, v in fsva_sys.items()},
                **{f"SigGen {k}": v for k, v in siggen_state.items()}
            }

            report_data.result_items.append(ResultItem(
                title="Signal Path Verification",
                status=status,
                image_paths=[image_path],
                config_info=merged_config,
                system_info=merged_sys,
                extra_info={
                    **marker_info,
                    "Threshold (dBm)": str(TEST_CONFIG["min_peak_level_dbm"])
                },
                summary="信号源到频谱仪链路验证"
            ))

        except Exception as e:
            report_data.overall_status = "ERROR"
            report_data.result_items.append(ResultItem(
                title="Test Execution Exception",
                status="ERROR",
                summary=str(e)
            ))
        finally:
            try:
                siggen.output_off()
            except Exception:
                pass

            try:
                fsva_inst.close()
            except Exception:
                pass

            try:
                siggen_inst.close()
            except Exception:
                pass

        pdf_path = PDFReportGenerator().generate_report(report_data, logo_path=logo_path)

        return {
            "timestamp": timestamp,
            "test_name": "siggen_fsva_path_test",
            "status": report_data.overall_status,
            "summary": "信号源 + 频谱仪联合测试完成",
            "pdf_path": pdf_path
        }