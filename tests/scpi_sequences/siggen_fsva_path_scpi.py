# -*- coding: utf-8 -*-
"""
脚本说明：
    信号源 + 频谱仪 联合测试专属配置。
"""

TEST_CONFIG = {
    "siggen_freq_hz": 1e9,
    "siggen_power_dbm": -20,
    "fsva_center_freq_hz": 1e9,
    "fsva_span_hz": 100e6,
    "fsva_rbw_hz": 1e6,
    "fsva_vbw_hz": 1e6,
    "fsva_ref_level_dbm": 0,
    "min_peak_level_dbm": -75
}


def apply_siggen_fsva_path_config(siggen_driver, fsva_driver):
    siggen_driver.reset()
    siggen_driver.set_frequency(TEST_CONFIG["siggen_freq_hz"])
    siggen_driver.set_power(TEST_CONFIG["siggen_power_dbm"])
    siggen_driver.output_on()

    fsva_driver.reset()
    fsva_driver.basic_setup(
        center_freq_hz=TEST_CONFIG["fsva_center_freq_hz"],
        span_hz=TEST_CONFIG["fsva_span_hz"],
        rbw_hz=TEST_CONFIG["fsva_rbw_hz"],
        vbw_hz=TEST_CONFIG["fsva_vbw_hz"],
        ref_level_dbm=TEST_CONFIG["fsva_ref_level_dbm"]
    )