# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本实现频谱扫描测试流程。
"""

import os
import matplotlib.pyplot as plt

from tests.test_base import TestBase
from instruments.instrument_factory import InstrumentFactory
from instruments.fsva_driver import FSVADriver
from dut.dut_controller import DUTController
from reports.report_models import TestReportData, ResultItem
from reports.pdf_report import PDFReportGenerator
from config.settings import IMAGE_DIR
from core.utils import ensure_dir, timestamp_str, safe_get, to_abs_path
from core.logger import setup_logger
from tests.scpi_sequences.spectrum_scan_scpi import TEST_CONFIG, apply_spectrum_scan_config

logger = setup_logger()


class SpectrumScanTest(TestBase):
    def __init__(self, system_config):
        self.system_config = system_config
        self.dut = DUTController()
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

    def run(self):
        timestamp = timestamp_str()
        company_name = safe_get(self.system_config, ["system", "company_name"], "N/A")
        logo_path = to_abs_path(safe_get(self.system_config, ["system", "logo_path"], ""))

        report_data = TestReportData(
            test_name="spectrum_scan_test",
            timestamp=timestamp,
            company_name=company_name,
            overall_status="PASS"
        )

        pdf_path = ""

        inst = InstrumentFactory.create_instrument_by_test(
            self.system_config, "spectrum_scan_test", "fsva"
        )
        if inst is None:
            report_data.overall_status = "ERROR"
            report_data.result_items.append(ResultItem(
                title="Instrument Connection",
                status="ERROR",
                summary="频谱仪连接失败"
            ))
            pdf_path = PDFReportGenerator().generate_report(report_data, logo_path=logo_path)
            return {
                "timestamp": timestamp,
                "test_name": "spectrum_scan_test",
                "status": report_data.overall_status,
                "summary": "频谱仪连接失败",
                "pdf_path": pdf_path
            }

        fsva = FSVADriver(inst)

        try:
            if not self.dut.connect():
                raise RuntimeError("DUT连接失败")

            self.dut.configure_tx_mode(freq_hz=TEST_CONFIG["center_freq_hz"], power_dbm=0)
            self.dut.start_tx()

            apply_spectrum_scan_config(fsva)

            for i in range(TEST_CONFIG["repeat_count"]):
                fsva.single_sweep()
                x_data, y_data = fsva.get_trace_data()
                config_info = fsva.get_current_config()
                system_info = fsva.get_system_info()
                peak_level = max(y_data) if y_data else -999
                status = "PASS" if peak_level >= TEST_CONFIG["min_peak_level_dbm"] else "FAIL"

                if status != "PASS":
                    report_data.overall_status = "FAIL"

                image_path = self._plot_trace(
                    x_data, y_data,
                    image_name=f"spectrum_scan_{timestamp}_{i + 1}.png",
                    title=f"Spectrum Scan Result {i + 1}"
                )

                report_data.result_items.append(ResultItem(
                    title=f"Spectrum Scan Result {i + 1}",
                    status=status,
                    image_paths=[image_path],
                    config_info=config_info,
                    system_info=system_info,
                    extra_info={
                        "Peak Level (dBm)": f"{peak_level:.3f}",
                        "Threshold (dBm)": str(TEST_CONFIG["min_peak_level_dbm"]),
                        "Scan Index": str(i + 1)
                    },
                    summary="频谱扫描测试结果"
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
                self.dut.stop_tx()
            except Exception:
                pass

            try:
                inst.close()
            except Exception:
                pass

        pdf_path = PDFReportGenerator().generate_report(report_data, logo_path=logo_path)

        return {
            "timestamp": timestamp,
            "test_name": "spectrum_scan_test",
            "status": report_data.overall_status,
            "summary": "频谱扫描测试完成",
            "pdf_path": pdf_path
        }