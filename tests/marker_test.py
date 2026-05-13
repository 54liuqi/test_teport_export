# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本实现 Marker 测试流程。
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
from tests.scpi_sequences.marker_test_scpi import TEST_CONFIG, apply_marker_test_config

logger = setup_logger()


class MarkerTest(TestBase):
    def __init__(self, system_config):
        self.system_config = system_config
        self.dut = DUTController()
        ensure_dir(IMAGE_DIR)

    def _plot_trace_with_marker(self, x_data, y_data, marker_info, image_name):
        image_path = os.path.join(IMAGE_DIR, image_name)
        x_mhz = [x / 1e6 for x in x_data]
        marker_freq = float(marker_info["Marker Frequency (Hz)"]) / 1e6
        marker_level = float(marker_info["Marker Level (dBm)"])

        plt.figure(figsize=(10, 5))
        plt.plot(x_mhz, y_data, linewidth=1.2, label="Trace")
        plt.scatter([marker_freq], [marker_level], color="red", label="Peak Marker")
        plt.annotate(
            f"{marker_freq:.3f} MHz\n{marker_level:.2f} dBm",
            (marker_freq, marker_level),
            textcoords="offset points",
            xytext=(10, 10)
        )
        plt.xlabel("Frequency (MHz)")
        plt.ylabel("Amplitude (dBm)")
        plt.title("Marker Test Result")
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.savefig(image_path, dpi=150)
        plt.close()
        return image_path

    def run(self):
        timestamp = timestamp_str()
        company_name = safe_get(self.system_config, ["system", "company_name"], "N/A")
        logo_path = to_abs_path(safe_get(self.system_config, ["system", "logo_path"], ""))

        report_data = TestReportData(
            test_name="marker_test",
            timestamp=timestamp,
            company_name=company_name,
            overall_status="PASS"
        )

        pdf_path = ""

        inst = InstrumentFactory.create_instrument_by_test(
            self.system_config, "marker_test", "fsva"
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
                "test_name": "marker_test",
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

            apply_marker_test_config(fsva)
            fsva.single_sweep()

            x_data, y_data = fsva.get_trace_data()
            marker_info = fsva.find_peak_marker(x_data, y_data)
            config_info = fsva.get_current_config()
            system_info = fsva.get_system_info()

            peak_level = float(marker_info["Marker Level (dBm)"])
            status = "PASS" if peak_level >= TEST_CONFIG["min_peak_level_dbm"] else "FAIL"
            if status != "PASS":
                report_data.overall_status = "FAIL"

            image_path = self._plot_trace_with_marker(
                x_data, y_data, marker_info, f"marker_test_{timestamp}.png"
            )

            report_data.result_items.append(ResultItem(
                title="Peak Marker Measurement",
                status=status,
                image_paths=[image_path],
                config_info=config_info,
                system_info=system_info,
                extra_info={
                    **marker_info,
                    "Threshold (dBm)": str(TEST_CONFIG["min_peak_level_dbm"])
                },
                summary="峰值 Marker 自动搜索测试"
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
            "test_name": "marker_test",
            "status": report_data.overall_status,
            "summary": "Marker测试完成",
            "pdf_path": pdf_path
        }