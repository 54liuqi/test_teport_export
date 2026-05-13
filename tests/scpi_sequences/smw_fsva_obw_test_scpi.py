# -*- coding: utf-8 -*-
"""
脚本说明：
    本脚本定义 SMW200A + FSVA 的 OBW 测试专属参数和 SCPI 配置流程。

主要功能：
    - 定义矢量信号源参数
    - 定义频谱仪 OBW 测试参数
    - 定义重复扫描次数
    - 提供本测试专用配置函数
"""

TEST_CONFIG = {
    "smw_rf_freq_hz": 10e9,
    "smw_rf_power_dbm": 0,
    "modulation": "16QAM",
    "symbol_rate_hz": 10e6,
    "filter_type": "RRC",
    "rolloff": 0.2,

    "fsva_center_freq_hz": 10e9,
    "fsva_span_hz": 40e6,
    "fsva_rbw_hz": 1e3,
    "fsva_vbw_hz": 1e3,
    "fsva_ref_level_dbm": 10,
    "fsva_sweep_time_s": 0.01,
    "detector": "RMS",

    "repeat_count": 10
}


def apply_smw_config(smw_driver):
    smw_driver.reset()
    smw_driver.set_rf_frequency(TEST_CONFIG["smw_rf_freq_hz"])
    smw_driver.set_rf_power(TEST_CONFIG["smw_rf_power_dbm"])
    smw_driver.configure_16qam_baseband(
        symbol_rate_hz=TEST_CONFIG["symbol_rate_hz"],
        rolloff=TEST_CONFIG["rolloff"]
    )
    smw_driver.rf_on()


def apply_fsva_obw_config(fsva_driver):
    fsva_driver.reset()
    fsva_driver.basic_setup(
        center_freq_hz=TEST_CONFIG["fsva_center_freq_hz"],
        span_hz=TEST_CONFIG["fsva_span_hz"],
        rbw_hz=TEST_CONFIG["fsva_rbw_hz"],
        vbw_hz=TEST_CONFIG["fsva_vbw_hz"],
        ref_level_dbm=TEST_CONFIG["fsva_ref_level_dbm"]
    )

    inst = fsva_driver.inst
    inst.write("DET RMS")
    inst.write(f"SWE:TIME {TEST_CONFIG['fsva_sweep_time_s']}")
    inst.write("INIT:CONT OFF")

    # 打开 OBW 功能
    inst.write("CALC:MARK:FUNC:POW:SEL OBW")