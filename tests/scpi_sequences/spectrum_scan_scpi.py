# -*- coding: utf-8 -*-
"""
脚本说明：
    频谱扫描测试专属 SCPI 配置。
"""

TEST_CONFIG = {
    "center_freq_hz": 1e9,
    "span_hz": 400e6,
    "rbw_hz": 1e6,
    "vbw_hz": 1e6,
    "ref_level_dbm": 0,
    "repeat_count": 2,
    "min_peak_level_dbm": -65
}


def apply_spectrum_scan_config(fsva_driver):
    fsva_driver.reset()
    fsva_driver.basic_setup(
        center_freq_hz=TEST_CONFIG["center_freq_hz"],
        span_hz=TEST_CONFIG["span_hz"],
        rbw_hz=TEST_CONFIG["rbw_hz"],
        vbw_hz=TEST_CONFIG["vbw_hz"],
        ref_level_dbm=TEST_CONFIG["ref_level_dbm"]
    )